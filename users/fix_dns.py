import socket
import sys
from django.core.mail.utils import DNS_NAME

class FakeSocket:
    @staticmethod
    def getfqdn(name=''):
        return 'localhost'

socket.getfqdn = FakeSocket.getfqdn
DNS_NAME.get_fqdn = FakeSocket.getfqdn
sys.modules['socket'].getfqdn = FakeSocket.getfqdn