from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import re
import pexpect
import paramiko

class SystemVxoaCCTlsConnectionVerificationTemp(FlowsHelpers,TestCase):
    """
    This is a VRF template for BIO Map use cases

    author: Natasha
    """
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.tb_para = ApMgmGlobals.getTestbed()
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.init()


    def init(self):
        pass

    def enable_spsshell(self,channel):
        channel.send("en\n")
        channel.send('_spsshell\n')
        output = ""
    def run_openssl_command(self,remote_host, client, remote_password, hostname, port, cipher,tls_version='tls1_2',appliance=True):
        # Create an SSH client
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        time.sleep(10)

        try:
            # Connect to the remote server
            ssh.connect(remote_host, username=client, password=remote_password)
            if tls_version=='tls1_2':
                # Construct the openssl command
                command = f"openssl s_client -connect {hostname}:{port} -cipher {cipher} -CApath '/var/opt/tms/certificates/x509ca/'"
            else:
                command = f"openssl s_client -connect {hostname}:{port} -cipher {cipher} -CApath '/var/opt/tms/certificates/x509ca/' -tls1_1"
            # Start an interactive session using pexpect
            channel = ssh.invoke_shell()

            # Send the openssl command
            if appliance:
                self.enable_spsshell(channel)
            time.sleep(10)
            try:
                # Send the openssl command
                channel.send(command + '\n')
                time.sleep(10)
                output = ""
                # Wait for the command to finish
                while True:
                    # Check if there is data available in the channel
                    if not channel.recv_ready():
                        break
                    # Receive data from the channel
                    received_data = channel.recv(4096).decode('utf-8')
                    output += received_data

                self.step.genInfo("Command Output:")
                self.step.genInfo(output)

                # Verify "CONNECTED" status
                if "CONNECTED" in output:
                    self.step.genInfo("Connection is established (CONNECTED).")
                    # Extract TLS information
                    tls_info = self.extract_tls_info(output)
                    self.step.genInfo("\nTLS Information:")
                    assert_true(self.expected_tls_info == tls_info,"TLS Information does not match the expected values.")
                else:
                    assert_true(False,"Connection could not be established.")
            finally:
                # Close the SSH channel
                channel.close()
        finally:
            # Close the SSH connection
            ssh.close()


    def extract_tls_info(self,openssl_output):
        # Extract cipher, TLS version, and server certificate details
        cipher_line = openssl_output.split("Cipher is ")[1].split("\n")[0]
        tls_version = openssl_output.split("Protocol  : ")[1].split("\n")[0]
        return {
            "Cipher": cipher_line,
            "TLS Version": tls_version,
        }

    def tearDown(self):
        try:
            pass
            # clearAllTgInfos(self.tgs)
            # list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)







