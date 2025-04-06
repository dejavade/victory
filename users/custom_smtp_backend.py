from django.core.mail.backends.smtp import EmailBackend
from django.conf import settings

class FixedEmailBackend(EmailBackend):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.source_address = None

    def open(self):
        if self.connection:
            return False
        
        try:
            self.connection = self.connection_class(
                host=self.host,
                port=self.port,
                local_hostname='localhost',
                timeout=self.timeout,
                source_address=self.source_address
            )
            
            if self.use_tls:
                self.connection.starttls()
            if self.username and self.password:
                self.connection.login(self.username, self.password)
            return True
        except Exception as e:
            if not self.fail_silently:
                raise
            return False