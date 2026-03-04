"""
Custom email backend for Django that uses certifi for SSL certificate verification.
Solves the "certificate verify failed" error on macOS.
"""
import ssl
import smtplib
import logging
from django.core.mail.backends.smtp import EmailBackend as DjangoSMTPBackend

logger = logging.getLogger(__name__)

try:
    import certifi
except ImportError:
    certifi = None


class CertifiSMTPBackend(DjangoSMTPBackend):
    """
    SMTP backend that uses certifi for SSL certificate verification.
    This solves SSL certificate issues on macOS and other systems.
    """

    def open(self):
        """
        Create SMTP connection using certifi for SSL certificate verification.
        """
        if self.connection is not None:
            return False

        try:
            logger.info(f"Opening SMTP connection to {self.host}:{self.port} with USE_SSL={self.use_ssl}")
            
            if self.use_ssl and certifi:
                # Create an SSL context using certifi certificates
                ssl_context = ssl.create_default_context(cafile=certifi.where())
                ssl_context.check_hostname = True
                ssl_context.verify_mode = ssl.CERT_REQUIRED
                
                logger.info("Using SMTP_SSL with certifi certificates")
                
                # Create SMTP_SSL connection with certifi SSL context
                self.connection = smtplib.SMTP_SSL(
                    self.host,
                    self.port,
                    local_hostname=None,
                    timeout=self.timeout,
                    context=ssl_context,
                )
            else:
                logger.info("Using standard SMTP connection")
                # Use parent class for TLS or standard SMTP
                self.connection = self._get_connection()
            
            logger.info("Connected, sending EHLO")
            self.connection.ehlo()
            
            if not self.use_ssl:
                logger.info("Starting STARTTLS")
                # For STARTTLS connections, use certifi context if available
                if certifi:
                    tls_context = ssl.create_default_context(cafile=certifi.where())
                    tls_context.check_hostname = True
                    tls_context.verify_mode = ssl.CERT_REQUIRED
                    self.connection.starttls(context=tls_context)
                else:
                    self.connection.starttls()
                
                self.connection.ehlo()
            
            logger.info(f"Attempting login with user: {self.username}")
            self.connection.login(self.username, self.password)
            logger.info("Login successful")
            
            return True
        except (smtplib.SMTPException, OSError) as e:
            logger.error(f"SMTP error: {type(e).__name__}: {e}")
            if not self.fail_silently:
                raise
            return False


