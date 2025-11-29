import logging
import asyncio
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import google.generativeai as genai
from agents.base_agent import LlmAgent, MemoryBank, InMemorySessionService
from data.schemas import ReminderRequest, ServiceType

logger = logging.getLogger(__name__)

class DeadlineReminderAgent(LlmAgent):
    """Long-running agent that manages deadline reminders for government services."""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash')
        self.memory_bank = MemoryBank()
        self.session_service = InMemorySessionService()
        self.active_reminders = {}
        self.is_running = False
        
        super().__init__("DeadlineReminderAgent", "Manages deadline reminders and notifications for government services")
    
    def set_reminder(self, reminder_request: ReminderRequest) -> Dict[str, Any]:
        """
        Set a new deadline reminder.
        
        Args:
            reminder_request: Reminder configuration
            
        Returns:
            Reminder confirmation
        """
        try:
            reminder_id = f"{reminder_request.service_type.value}_{reminder_request.user_email}_{datetime.now().timestamp()}"
            
            # Parse deadline date
            deadline_date = datetime.strptime(reminder_request.deadline_date, "%Y-%m-%d")
            
            # Calculate reminder dates
            reminder_dates = []
            for days_before in reminder_request.reminder_days:
                reminder_date = deadline_date - timedelta(days=days_before)
                if reminder_date > datetime.now():
                    reminder_dates.append({
                        "date": reminder_date,
                        "days_before": days_before
                    })
            
            # Store reminder
            reminder_data = {
                "id": reminder_id,
                "service_type": reminder_request.service_type.value,
                "deadline_date": deadline_date,
                "user_email": reminder_request.user_email,
                "reminder_dates": reminder_dates,
                "created_at": datetime.now(),
                "status": "active"
            }
            
            self.active_reminders[reminder_id] = reminder_data
            
            # Store in memory
            self.memory_bank.store(f"reminder_{reminder_id}", reminder_data)
            
            logger.info(f"Reminder set for {reminder_request.service_type.value}: {reminder_id}")
            
            return {
                "success": True,
                "reminder_id": reminder_id,
                "deadline_date": reminder_request.deadline_date,
                "reminder_count": len(reminder_dates),
                "next_reminder": reminder_dates[0]["date"].isoformat() if reminder_dates else None
            }
            
        except Exception as e:
            logger.error(f"Failed to set reminder: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def cancel_reminder(self, reminder_id: str) -> Dict[str, Any]:
        """
        Cancel an existing reminder.
        
        Args:
            reminder_id: ID of the reminder to cancel
            
        Returns:
            Cancellation confirmation
        """
        try:
            if reminder_id in self.active_reminders:
                self.active_reminders[reminder_id]["status"] = "cancelled"
                del self.active_reminders[reminder_id]
                
                logger.info(f"Reminder cancelled: {reminder_id}")
                return {"success": True, "message": "Reminder cancelled successfully"}
            else:
                return {"success": False, "error": "Reminder not found"}
                
        except Exception as e:
            logger.error(f"Failed to cancel reminder: {e}")
            return {"success": False, "error": str(e)}
    
    def list_active_reminders(self, user_email: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        List active reminders, optionally filtered by user email.
        
        Args:
            user_email: Filter by user email (optional)
            
        Returns:
            List of active reminders
        """
        try:
            reminders = []
            for reminder_id, reminder_data in self.active_reminders.items():
                if user_email is None or reminder_data["user_email"] == user_email:
                    reminders.append({
                        "id": reminder_id,
                        "service_type": reminder_data["service_type"],
                        "deadline_date": reminder_data["deadline_date"].strftime("%Y-%m-%d"),
                        "user_email": reminder_data["user_email"],
                        "status": reminder_data["status"],
                        "remaining_reminders": len([
                            r for r in reminder_data["reminder_dates"] 
                            if r["date"] > datetime.now()
                        ])
                    })
            
            logger.info(f"Listed {len(reminders)} active reminders")
            return reminders
            
        except Exception as e:
            logger.error(f"Failed to list reminders: {e}")
            return []
    
    async def start_reminder_loop(self):
        """Start the long-running reminder checking loop."""
        self.is_running = True
        logger.info("Deadline reminder loop started")
        
        while self.is_running:
            try:
                await self._check_and_send_reminders()
                await asyncio.sleep(3600)  # Check every hour
            except Exception as e:
                logger.error(f"Error in reminder loop: {e}")
                await asyncio.sleep(300)  # Wait 5 minutes before retrying
    
    def stop_reminder_loop(self):
        """Stop the reminder checking loop."""
        self.is_running = False
        logger.info("Deadline reminder loop stopped")
    
    async def _check_and_send_reminders(self):
        """Check for due reminders and send notifications."""
        current_time = datetime.now()
        
        for reminder_id, reminder_data in list(self.active_reminders.items()):
            try:
                # Check if any reminder dates are due
                for reminder_info in reminder_data["reminder_dates"]:
                    reminder_date = reminder_info["date"]
                    
                    # If reminder time has passed and we haven't sent it yet
                    if (current_time >= reminder_date and 
                        current_time <= reminder_date + timedelta(hours=1)):
                        
                        await self._send_reminder_notification(reminder_data, reminder_info)
                
                # Clean up expired reminders
                if current_time > reminder_data["deadline_date"]:
                    del self.active_reminders[reminder_id]
                    logger.info(f"Removed expired reminder: {reminder_id}")
                    
            except Exception as e:
                logger.error(f"Error processing reminder {reminder_id}: {e}")
    
    async def _send_reminder_notification(self, reminder_data: Dict[str, Any], reminder_info: Dict[str, Any]):
        """Send a reminder notification."""
        try:
            # Generate personalized reminder message using Gemini
            prompt = f"""
                Create a helpful reminder message for a government service deadline.

                Service Type: {reminder_data['service_type']}
                Deadline Date: {reminder_data['deadline_date'].strftime('%Y-%m-%d')}
                Days Until Deadline: {reminder_info['days_before']}
                User Email: {reminder_data['user_email']}

                Create a professional, helpful reminder that includes:
                1. Clear subject line
                2. Friendly greeting
                3. Reminder of the deadline
                4. Suggested next steps
                5. Contact information for help

                Keep it concise and actionable.
            """
            
            response = self.model.generate_content(prompt)
            reminder_message = response.text.strip()
            
            # In a production system, this would send actual email/SMS
            # For now, we'll log the notification
            logger.info(f"REMINDER NOTIFICATION SENT:")
            logger.info(f"To: {reminder_data['user_email']}")
            logger.info(f"Service: {reminder_data['service_type']}")
            logger.info(f"Days until deadline: {reminder_info['days_before']}")
            logger.info(f"Message: {reminder_message[:200]}...")
            
            # Store notification in memory
            self.memory_bank.store(f"notification_{reminder_data['id']}_{reminder_info['days_before']}", {
                "reminder_id": reminder_data["id"],
                "sent_at": datetime.now().isoformat(),
                "days_before": reminder_info["days_before"],
                "message": reminder_message
            })
            
        except Exception as e:
            logger.error(f"Failed to send reminder notification: {e}")
    
    def get_reminder_status(self, reminder_id: str) -> Dict[str, Any]:
        """
        Get the status of a specific reminder.
        
        Args:
            reminder_id: ID of the reminder
            
        Returns:
            Reminder status information
        """
        try:
            if reminder_id in self.active_reminders:
                reminder_data = self.active_reminders[reminder_id]
                current_time = datetime.now()
                
                upcoming_reminders = [
                    r for r in reminder_data["reminder_dates"]
                    if r["date"] > current_time
                ]
                
                return {
                    "found": True,
                    "status": reminder_data["status"],
                    "service_type": reminder_data["service_type"],
                    "deadline_date": reminder_data["deadline_date"].strftime("%Y-%m-%d"),
                    "days_until_deadline": (reminder_data["deadline_date"] - current_time).days,
                    "upcoming_reminders": len(upcoming_reminders),
                    "next_reminder": upcoming_reminders[0]["date"].isoformat() if upcoming_reminders else None
                }
            else:
                return {"found": False, "error": "Reminder not found"}
                
        except Exception as e:
            logger.error(f"Failed to get reminder status: {e}")
            return {"found": False, "error": str(e)}