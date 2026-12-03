"""
Session Manager Library
This module provides functions to manage GMS and Appliance sessions with custom credentials.

Supports both regular and paramiko-based ApplianceSession implementations.
"""

import logging
from api.common.gmsrestsession import createGmsRestSession, closeGmsRestSession
from api.common.appliancerestsession import getApplianceRestSession, closeApplianceSession
from api.common.globals import GmsTestGlobals, ApMgmGlobals

# Try to import ApplianceSession - support both implementations
try:
    from api.common.appliancecli import ApplianceSession
except ImportError:
    try:
        from api.common.appliancecli_paramiko import ApplianceSession
    except ImportError:
        raise ImportError("Could not import ApplianceSession from either appliancecli or appliancecli_paramiko")

logger = logging.getLogger(__name__)


class SessionManager:
    """
    Manages GMS and Appliance sessions with custom credentials.
    """

    @staticmethod
    def recreate_gms_rest_session(custom_username=None, custom_password=None):
        """
        Close existing GMS REST session and create a new one with custom credentials.

        Args:
            custom_username (str): Custom username for GMS login. If None, uses default from GmsTestGlobals.
            custom_password (str): Custom password for GMS login. If None, uses default from GmsTestGlobals.

        Returns:
            str: Cookie for the new GMS REST session.

        Example:
            cookie = SessionManager.recreate_gms_rest_session("newuser", "<redacted>")
        """
        logger.info("Recreating GMS REST session with custom credentials")

        # Store original credentials
        host = GmsTestGlobals.getGMSHost()
        original_username = host['login']
        original_password = host['password']

        try:
            # Create new session with custom credentials if provided
            if custom_username:
                host['login'] = custom_username
            if custom_password:
                host['password'] = custom_password

            # Create new session
            cookie = createGmsRestSession()
            logger.info(f"GMS REST session created successfully with user: {host['login']}")
            return cookie

        except Exception as e:
            logger.error(f"Failed to create GMS REST session: {str(e)}")
            # Restore original credentials
            host['login'] = original_username
            host['password'] = original_password
            raise
        finally:
            # Restore original credentials if you want to revert
            # Uncomment these lines if you want to restore original credentials after session creation
            # host['login'] = original_username
            # host['password'] = original_password
            pass

    @staticmethod
    def recreate_appliance_rest_session(sp_dict, custom_username=None, custom_password=None):
        """
        Close existing appliance REST session and create a new one with custom credentials.

        Args:
            sp_dict (dict): Appliance dictionary with mgmt_addr, login, password keys.
            custom_username (str): Custom username for appliance login. If None, uses sp_dict['login'].
            custom_password (str): Custom password for appliance login. If None, uses sp_dict['password'].

        Returns:
            str: Cookie/token for the new appliance REST session.

        Example:
            sp = ApMgmGlobals.getAppliance()
            token = SessionManager.recreate_appliance_rest_session(sp, "admin", "<redacted>")
        """
        logger.info(f"Recreating Appliance REST session for {sp_dict['mgmt_addr']}")

        # Store original credentials
        original_username = sp_dict['login']
        original_password = sp_dict['password']

        try:
            # Update credentials if provided
            if custom_username:
                sp_dict['login'] = custom_username
            if custom_password:
                sp_dict['password'] = custom_password

            # Create new session
            cookie = getApplianceRestSession(sp_dict)
            logger.info(f"Appliance REST session created successfully with user: {sp_dict['login']}")
            return cookie

        except Exception as e:
            logger.error(f"Failed to create Appliance REST session: {str(e)}")
            # Restore original credentials
            sp_dict['login'] = original_username
            sp_dict['password'] = original_password
            raise
        finally:
            # Restore original credentials if needed
            # Uncomment these lines if you want to restore original credentials after session creation
            # sp_dict['login'] = original_username
            # sp_dict['password'] = original_password
            pass

    @staticmethod
    def recreate_appliance_cli_session(sp_dict, custom_username=None, custom_password=None, ssh_private_key=None, logfile=None):
        """
        Close existing appliance CLI session and create a new one with custom credentials.

        Args:
            sp_dict (dict): Appliance dictionary with mgmt_addr, login, password keys.
            custom_username (str): Custom username for appliance CLI login. If None, uses sp_dict['login'].
            custom_password (str): Custom password for appliance CLI login. If None, uses sp_dict['password'].
            ssh_private_key (str): Path to SSH private key file for key-based authentication.
            logfile (str): Path to log file for session logging.

        Returns:
            ApplianceSession: New appliance CLI session object.

        Example:
            sp = ApMgmGlobals.getAppliance()
            spsession = SessionManager.recreate_appliance_cli_session(sp, "admin", "<redacted>")
        """
        logger.info(f"Recreating Appliance CLI session for {sp_dict['mgmt_addr']}")

        # Store original credentials
        original_username = sp_dict.get('login')
        original_password = sp_dict.get('password')

        try:
            # Create new session with custom credentials
            username = custom_username if custom_username else original_username
            password = custom_password if custom_password else original_password

            # Create new ApplianceSession
            spsession = ApplianceSession(
                session=sp_dict,
                logfile=logfile,
                user=username,
                password=password,
                ssh_private_key=ssh_private_key
            )

            logger.info(f"Appliance CLI session created successfully with user: {username}")
            return spsession

        except Exception as e:
            logger.error(f"Failed to create Appliance CLI session: {str(e)}")
            raise

    @staticmethod
    def close_appliance_cli_session(spsession):
        """
        Close an existing appliance CLI session.

        Args:
            spsession (ApplianceSession): Appliance CLI session to close.

        Example:
            SessionManager.close_appliance_cli_session(spsession)
        """
        try:
            if spsession:
                spsession.close()
                logger.info("Appliance CLI session closed successfully")
        except Exception as e:
            logger.warning(f"Error closing Appliance CLI session: {str(e)}")

    @staticmethod
    def recreate_multiple_appliance_cli_sessions(sp_list, custom_username=None, custom_password=None, ssh_private_key=None):
        """
        Create multiple appliance CLI sessions with custom credentials.

        Args:
            sp_list (list): List of appliance dictionaries.
            custom_username (str): Custom username for all appliances. If None, uses default from each sp dict.
            custom_password (str): Custom password for all appliances. If None, uses default from each sp dict.
            ssh_private_key (str): Path to SSH private key file for key-based authentication.

        Returns:
            list: List of ApplianceSession objects.

        Example:
            sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
            spsessions = SessionManager.recreate_multiple_appliance_cli_sessions(sps, "admin", "<redacted>")
        """
        logger.info(f"Creating {len(sp_list)} Appliance CLI sessions with custom credentials")

        spsessions = []
        for sp in sp_list:
            try:
                session = SessionManager.recreate_appliance_cli_session(
                    sp_dict=sp,
                    custom_username=custom_username,
                    custom_password=custom_password,
                    ssh_private_key=ssh_private_key
                )
                spsessions.append(session)
            except Exception as e:
                logger.error(f"Failed to create session for appliance {sp.get('mgmt_addr')}: {str(e)}")
                # Close already created sessions on failure
                for s in spsessions:
                    SessionManager.close_appliance_cli_session(s)
                raise

        return spsessions

    @staticmethod
    def close_multiple_appliance_cli_sessions(spsessions):
        """
        Close multiple appliance CLI sessions.

        Args:
            spsessions (list): List of ApplianceSession objects to close.

        Example:
            SessionManager.close_multiple_appliance_cli_sessions(spsessions)
        """
        for session in spsessions:
            SessionManager.close_appliance_cli_session(session)

    @staticmethod
    def restore_original_credentials_gms(original_username, original_password):
        """
        Restore original GMS credentials.

        Args:
            original_username (str): Original username to restore.
            original_password (str): Original password to restore.

        Example:
            SessionManager.restore_original_credentials_gms("admin", "<redacted>")
        """
        host = GmsTestGlobals.getGMSHost()
        host['login'] = original_username
        host['password'] = original_password
        logger.info(f"GMS credentials restored to user: {original_username}")

    @staticmethod
    def restore_original_credentials_appliance(sp_dict, original_username, original_password):
        """
        Restore original appliance credentials.

        Args:
            sp_dict (dict): Appliance dictionary to update.
            original_username (str): Original username to restore.
            original_password (str): Original password to restore.

        Example:
            SessionManager.restore_original_credentials_appliance(sp, "admin", "<redacted>")
        """
        sp_dict['login'] = original_username
        sp_dict['password'] = original_password
        logger.info(f"Appliance {sp_dict['mgmt_addr']} credentials restored to user: {original_username}")

    @staticmethod
    def execute_cli_command_as_user(sp_dict, username, password, command, timeout=30, ssh_private_key=None):
        """
        Execute a single CLI command as a specific user and return the output.
        This is a convenience method that creates a session, executes the command, and closes the session.

        Args:
            sp_dict (dict): Appliance dictionary.
            username (str): Username for authentication.
            password (str): Password for authentication.
            command (str): CLI command to execute.
            timeout (int): Command timeout in seconds.
            ssh_private_key (str): Path to SSH private key file.

        Returns:
            str: Command output.

        Example:
            output = SessionManager.execute_cli_command_as_user(
                sp, "testuser", "<redacted>", "show usernames"
            )
        """
        spsession = None
        try:
            spsession = SessionManager.recreate_appliance_cli_session(
                sp_dict=sp_dict,
                custom_username=username,
                custom_password=password,
                ssh_private_key=ssh_private_key
            )
            output = spsession.execute(command, timeout=timeout)
            return output
        finally:
            if spsession:
                SessionManager.close_appliance_cli_session(spsession)

    @staticmethod
    def verify_cli_output_as_user(sp_dict, username, password, command, expected_string, timeout=30):
        """
        Execute a CLI command as a specific user and verify the output contains expected string.

        Args:
            sp_dict (dict): Appliance dictionary.
            username (str): Username for authentication.
            password (str): Password for authentication.
            command (str): CLI command to execute.
            expected_string (str): String expected in the output.
            timeout (int): Command timeout in seconds.

        Returns:
            bool: True if expected string found in output, False otherwise.

        Example:
            result = SessionManager.verify_cli_output_as_user(
                sp, "testuser", "<redacted>", "show usernames", "testuser"
            )
        """
        output = SessionManager.execute_cli_command_as_user(
            sp_dict, username, password, command, timeout
        )
        return expected_string in output

    @staticmethod
    def get_session_with_credentials(sp_dict, username=None, password=None, ssh_private_key=None, logfile=None):
        """
        Get an appliance CLI session with specified credentials.
        If username/password not provided, uses defaults from sp_dict.

        Args:
            sp_dict (dict): Appliance dictionary.
            username (str): Custom username (optional).
            password (str): Custom password (optional).
            ssh_private_key (str): Path to SSH private key file (optional).
            logfile (str): Path to log file (optional).

        Returns:
            ApplianceSession: Appliance CLI session object.

        Example:
            # Use default credentials
            session = SessionManager.get_session_with_credentials(sp)

            # Use custom credentials
            session = SessionManager.get_session_with_credentials(
                sp, username="testuser", password="<redacted>"
            )
        """
        return SessionManager.recreate_appliance_cli_session(
            sp_dict=sp_dict,
            custom_username=username,
            custom_password=password,
            ssh_private_key=ssh_private_key,
            logfile=logfile
        )


class ApplianceSessionContext:
    """
    Context manager for appliance CLI sessions.
    Automatically closes the session when exiting the context.

    Example:
        with ApplianceSessionContext(sp, "testuser", "<redacted>") as session:
            output = session.execute("show usernames")
            # Session is automatically closed when exiting the with block
    """

    def __init__(self, sp_dict, username=None, password=None, ssh_private_key=None, logfile=None):
        """
        Initialize the context manager.

        Args:
            sp_dict (dict): Appliance dictionary.
            username (str): Custom username (optional).
            password (str): Custom password (optional).
            ssh_private_key (str): Path to SSH private key file (optional).
            logfile (str): Path to log file (optional).
        """
        self.sp_dict = sp_dict
        self.username = username
        self.password = password
        self.ssh_private_key = ssh_private_key
        self.logfile = logfile
        self.session = None

    def __enter__(self):
        """Enter the context - create and return the session."""
        self.session = SessionManager.recreate_appliance_cli_session(
            sp_dict=self.sp_dict,
            custom_username=self.username,
            custom_password=self.password,
            ssh_private_key=self.ssh_private_key,
            logfile=self.logfile
        )
        return self.session

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit the context - close the session."""
        if self.session:
            SessionManager.close_appliance_cli_session(self.session)
        return False  # Don't suppress exceptions


class GmsSessionContext:
    """
    Context manager for GMS REST sessions.
    Automatically restores original credentials when exiting the context.

    Example:
        with GmsSessionContext("testuser", "<redacted>") as cookie:
            result = getGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES)
            # Original credentials are automatically restored when exiting
    """

    def __init__(self, username, password):
        """
        Initialize the context manager.

        Args:
            username (str): Custom username.
            password (str): Custom password.
        """
        self.username = username
        self.password = password
        self.original_username = None
        self.original_password = None

    def __enter__(self):
        """Enter the context - store original credentials and create new session."""
        host = GmsTestGlobals.getGMSHost()
        self.original_username = host['login']
        self.original_password = host['password']

        cookie = SessionManager.recreate_gms_rest_session(
            custom_username=self.username,
            custom_password=self.password
        )
        return cookie

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit the context - restore original credentials."""
        if self.original_username and self.original_password:
            SessionManager.restore_original_credentials_gms(
                self.original_username,
                self.original_password
            )
        return False  # Don't suppress exceptions


# Convenience functions for common use cases
def create_gms_session_with_custom_user(username, password):
    """
    Convenience function to create a GMS REST session with custom credentials.

    Args:
        username (str): Custom username.
        password (str): Custom password.

    Returns:
        str: Cookie for the GMS REST session.
    """
    return SessionManager.recreate_gms_rest_session(username, password)


def create_appliance_cli_session_with_custom_user(sp_dict, username, password, ssh_private_key=None):
    """
    Convenience function to create an Appliance CLI session with custom credentials.

    Args:
        sp_dict (dict): Appliance dictionary.
        username (str): Custom username.
        password (str): Custom password.
        ssh_private_key (str): Path to SSH private key file.

    Returns:
        ApplianceSession: Appliance CLI session object.
    """
    return SessionManager.recreate_appliance_cli_session(sp_dict, username, password, ssh_private_key)


def create_appliance_rest_session_with_custom_user(sp_dict, username, password):
    """
    Convenience function to create an Appliance REST session with custom credentials.

    Args:
        sp_dict (dict): Appliance dictionary.
        username (str): Custom username.
        password (str): Custom password.

    Returns:
        str: Cookie/token for the Appliance REST session.
    """
    return SessionManager.recreate_appliance_rest_session(sp_dict, username, password)

