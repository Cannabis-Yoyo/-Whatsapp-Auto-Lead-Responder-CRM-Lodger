"""Email service for sending notifications via Gmail SMTP."""
import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from flask import current_app

logger = logging.getLogger(__name__)


class EmailService:
    """Service for sending email notifications via Gmail SMTP."""
    
    def __init__(self):
        self.smtp_host = current_app.config.get('SMTP_HOST')
        self.smtp_port = current_app.config.get('SMTP_PORT')
        self.smtp_user = current_app.config.get('SMTP_USER')
        self.smtp_password = current_app.config.get('SMTP_PASSWORD')
        self.notification_email = current_app.config.get('NOTIFICATION_EMAIL')
        self.business_name = current_app.config.get('BUSINESS_NAME', 'Tech Support')
        
        self.enabled = bool(self.smtp_user and self.smtp_password and self.notification_email)
        
        if not self.enabled:
            logger.warning("Email service not fully configured")
    
    def send_new_lead_notification(self, phone_number: str, message: str) -> bool:
        """
        Send email notification for new lead.
        
        Args:
            phone_number: Contact phone number
            message: First message from contact
            
        Returns:
            True if sent successfully, False otherwise
        """
        if not self.enabled:
            logger.warning("Email service not enabled (missing configuration)")
            return False
        
        try:
            subject = f"🔔 New WhatsApp Lead: {phone_number}"
            
            # Truncate message preview
            message_preview = message[:200] + "..." if len(message) > 200 else message
            
            # Build email body
            body = self._build_lead_email_body(phone_number, message_preview)
            
            # Send email
            return self._send_email(
                to_email=self.notification_email,
                subject=subject,
                body=body
            )
            
        except Exception as e:
            logger.error(f"Error sending lead notification: {str(e)}")
            return False
    
    def _build_lead_email_body(self, phone_number: str, message_preview: str) -> str:
        """
        Build HTML email body for new lead.
        
        Args:
            phone_number: Contact phone
            message_preview: Message preview
            
        Returns:
            HTML email body
        """
        timestamp = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')
        
        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #4CAF50; color: white; padding: 20px; text-align: center; }}
                .content {{ background-color: #f9f9f9; padding: 20px; margin-top: 20px; }}
                .field {{ margin: 10px 0; }}
                .label {{ font-weight: bold; color: #333; }}
                .value {{ color: #666; }}
                .footer {{ margin-top: 20px; padding-top: 20px; border-top: 1px solid #ddd; font-size: 12px; color: #888; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h2>🔔 New WhatsApp Lead!</h2>
                </div>
                <div class="content">
                    <p>A new contact just reached out via WhatsApp!</p>
                    
                    <div class="field">
                        <span class="label">📱 Phone Number:</span>
                        <span class="value">{phone_number}</span>
                    </div>
                    
                    <div class="field">
                        <span class="label">💬 First Message:</span>
                        <div class="value" style="background: white; padding: 10px; margin-top: 5px; border-left: 3px solid #4CAF50;">
                            "{message_preview}"
                        </div>
                    </div>
                    
                    <div class="field">
                        <span class="label">🕐 Timestamp:</span>
                        <span class="value">{timestamp}</span>
                    </div>
                    
                    <p style="margin-top: 20px; padding: 15px; background: #fff3cd; border-left: 3px solid #ffc107;">
                        <strong>Note:</strong> This is their first time contacting us. The auto-responder has already sent an initial reply.
                    </p>
                </div>
                <div class="footer">
                    <p>{self.business_name} - WhatsApp Auto-Responder</p>
                    <p>Automated Lead Notification System</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html
    
    def _send_email(self, to_email: str, subject: str, body: str) -> bool:
        """
        Send email via SMTP.
        
        Args:
            to_email: Recipient email
            subject: Email subject
            body: Email body (HTML)
            
        Returns:
            True if sent successfully
        """
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = self.smtp_user
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Attach HTML body
            msg.attach(MIMEText(body, 'html'))
            
            # Connect to SMTP server
            logger.info(f"Connecting to SMTP server: {self.smtp_host}:{self.smtp_port}")
            
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            logger.info(f"Email sent successfully to {to_email}")
            return True
            
        except smtplib.SMTPAuthenticationError:
            logger.error("SMTP authentication failed - check username/password")
            return False
            
        except smtplib.SMTPException as e:
            logger.error(f"SMTP error: {str(e)}")
            return False
            
        except Exception as e:
            logger.error(f"Unexpected error sending email: {str(e)}")
            return False
