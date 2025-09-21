import ssl

import ldap3
from fastapi import HTTPException
from ldap3.core.exceptions import LDAPSocketOpenError

from app.logging.local_logging import stack_trace
from config import config
from ldap3.core.exceptions import LDAPBindError

from app.database import logger
from config import config



def authenticate(username: str, password: str):
    if config.ENVIRONMENT == "PROD":
        logger.info("Entered PROD Authentication with AD")
        domain = config.LDAP_SERVER
        basedn = config.LDAP_USER_DN
        ldapcert = config.LDAP_CERT
        tls = ldap3.Tls(validate=ssl.CERT_REQUIRED, ca_certs_file=ldapcert)
        server = ldap3.Server(domain, use_ssl=True, tls=tls)
        fulluser = '%s@%s' % (username, domain)
        try:
            ldap_conn = ldap3.Connection(server, user=fulluser, password=password, auto_bind=True)
            passed = True
            logger.info("User has been authenticated with AD")
        except LDAPBindError as e:
            passed = False
            logger.error(f"Error while binding connection: {str(e)} ")
            raise HTTPException(status_code=401, detail="Invalid LDAP/AD credentials")
        ldap_conn.unbind()
        return passed
    else:
        try:
            server = ldap3.Server(config.LDAP_SERVER)
            user_dn = config.LDAP_USER_DN.format(username)
            conn = ldap3.Connection(server, user_dn, password, auto_bind="NONE")
            if not conn.bind():
                logger.error(f"Invalid LDAP credentials\n{stack_trace}")
                raise HTTPException(status_code=401, detail="Invalid LDAP credentials")
            conn.unbind()
            return True
        except LDAPSocketOpenError as e:
            logger.error(f"Could not connect to LDAP server: {str(e)}")
            raise HTTPException(status_code=503, detail="LDAP server is unavailable")
    
    
