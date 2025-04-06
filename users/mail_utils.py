from django.core.mail.utils import DNS_NAME

DNS_NAME.get_fqdn = lambda: 'localhost'