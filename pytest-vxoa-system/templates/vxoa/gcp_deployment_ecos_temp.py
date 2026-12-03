import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.globals import *


from google.cloud import compute_v1
import os
import paramiko
import time
import re
import sys
import urllib.request, urllib.parse, urllib.error


class GcpDeploymentEcosTemp():
    """
    :Template file for EdgeConnect Deployment in GCP

    Steps in this Template File:
    1. Create Firewall in GCP.
    2. Create EdgeConnect VM Instance.
    3. Get External IP of the deployed EdgeConnect.
    4. Connect to the EdgeConnect via SSH and reset password.
    5. Get the latest version of the EdgeConnect and download the corresponding image and copy it to the EdgeConnect.
    6. Upgrade the EdgeConnect with the new image and reboot.
    7. Verify Upgrade.
    8. Delete Firewall.
    9. Delete EdgeConnect Instance.

    author: nikhitha
    """

    def init(self):
        """
        Initializes the Zone and Region

        :param:

        :return zone: Zone the EdgeConnect is to be deployed in
        :return region: Region based on zone
        """
        zone = self.drive_data['zone_asia_east1'][0]
        region = self.drive_data['region'][0]
        return zone, region

    def setUp(self):
        """
        Initializes the required parameters for EdgeConnect deployment in GCP

        :param:

        :return:
        """
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = os.getcwd() + "/testsuites/system/vxoa/ecos_gcp/new-one-click-gcp.json"
        self.project_id = self.drive_data['project_id'][0]
        self.firewall_name = self.drive_data['firewall_name'][0]
        self.mgmt0 = self.drive_data['vpc_network'][0]
        self.wan0 = self.drive_data['vpc_network'][1]
        self.lan0 = self.drive_data['vpc_network'][2]
        self.flow_direction = self.drive_data['flow_direction'][0]
        self.protocol = self.drive_data['ip_protocol'][0]
        self.priority = self.drive_data['fw_priority'][0]
        self.instance_name = self.drive_data['instance_name'][0]
        self.zone, self.region = self.init()
        self.machine_type = "projects/" + self.project_id + "/zones/" + self.zone + "/machineTypes/" + self.drive_data['machine_type'][0]
        self.source_image = "projects/sp-project-public/global/images/" + self.drive_data['source_image'][0]
        self.disk_type = "https://www.googleapis.com/compute/v1/projects/" + self.project_id + "/zones/" + self.zone + "/diskTypes/" + self.drive_data['all_boot_disks'][0]
        self.disk_size = self.drive_data['gb_disk_size'][0]
        self.ssh_key = self.drive_data['ssh_keys'][0]
        self.network_tier = self.drive_data['network_tiers'][1]
        self.service_acc_email = self.drive_data['service_acc_emails'][0]
        self.ssh_username = self.drive_data['usernames'][1]
        self.ecos_password = self.drive_data['ecos_password'][0]
        cwd = os.getcwd().split("/")
        self.path = "/".join(cwd[:len(cwd)])
        self.key_file = self.path + "/testsuites/system/vxoa/ecos_gcp/gcp-public.pem"
        self.ver = os.getenv('VXOA_BRANCH')
        self.base_url = ("http://" + lab_credentials.get('ip_2170') + "/builds/latest")
        self.is_instance_deleted = False
        self.is_firewall_deleted = False

    def createFirewall(self):
        """
        Creates a Firewall Rule for the EdgeConnect to be deployed in GCP using the compute_v1 module.

        :param:

        :return:
        """
        self.step.genStep("Create Firewall for mgmt0 interface")
        # Get the current host's (local ubuntu vm or jenkins slave node) public IP address
        curr_host_public_ip = urllib.request.urlopen('https://ifconfig.me').read().decode('utf8')
        firewall_body = {
            "name": self.firewall_name,
            "network": "projects/"+self.project_id +"/global/networks/"+self.mgmt0,
            "direction": self.flow_direction,
            "allowed": [
                {
                    "I_p_protocol": self.protocol
                }
            ],
            "priority": int(self.priority),
            "source_ranges": [
                f"{curr_host_public_ip}/32"
            ],
            "disabled": False,
            "log_config": {
                "enable": False
            },
        }

        firewall_client = compute_v1.FirewallsClient()
        firewall_operation = firewall_client.insert(project=self.project_id, firewall_resource=firewall_body)
        firewall_result = firewall_operation.result()
        self.step.genInfo("Firewall Data:")
        self.step.genInfo(firewall_body)
        self.step.genInfo("Firewall %s Created Successfully." % self.firewall_name)

    def createEcosInstance(self):
        """
        Creates an EdgeConnect Instance in GCP Using the compute_v1 module and the ECOS image file

        :param:

        :return:

        """
        self.step.genStep("Create EdgeConnect VM Instance.")
        instance_body = {
            "name": self.instance_name,
            "zone": self.zone,
            "machine_type": self.machine_type,
            "can_ip_forward": True,
            "cpu_platform": "Intel Broadwell",
            "deletion_protection": False,
            "disks": [
                {
                    "initialize_params": {
                        "source_image": self.source_image,
                        "disk_type": self.disk_type,
                        "disk_size_gb": self.disk_size,
                    },
                    "auto_delete": True,
                    "boot": True,
                    "mode": "READ_WRITE",
                    "interface": "SCSI",
                }
            ],
            "labels": {
                "goog-dm": "ecorg-unity-ecos"
            },

            "metadata": {
                "items": [
                    {
                        "value": self.ssh_key,
                        "key": "ssh-keys"
                    },
                    {
                        "value": "true",
                        "key": "serial-port-enable"
                    }
                ]
            },

            "network_interfaces": [
                {
                    "name": "nic0",
                    "network": "projects/" + self.project_id + "/global/networks/" + self.mgmt0,
                    "access_configs": [
                        {
                            "network_tier": self.network_tier
                        }
                    ],
                    "subnetwork": "projects/" + self.project_id + "/regions/" + self.region + "/subnetworks/" + self.mgmt0 +"-"+ self.region
                },
                {
                    "name": "nic1",
                    "network": "projects/" + self.project_id + "/global/networks/" + self.wan0,
                    "access_configs": [
                        {
                            "network_tier": self.network_tier
                        }
                    ],
                    "subnetwork": "projects/" + self.project_id + "/regions/" + self.region + "/subnetworks/" + self.wan0 +"-"+ self.region
                },
                {
                    "name": "nic2",
                    "network": "projects/" + self.project_id + "/global/networks/" + self.lan0,
                    "subnetwork": "projects/" + self.project_id + "/regions/" + self.region + "/subnetworks/" + self.lan0 +"-"+ self.region,
                }
            ],

            "satisfies_pzi": False,
            "scheduling": {
                "on_host_maintenance": "MIGRATE",
                "provisioning_model": "STANDARD",
                "automatic_restart": True,
                "preemptible": False
            },

            "service_accounts": [
                {
                    "email": self.service_acc_email,
                    "scopes": [
                        "https://www.googleapis.com/auth/compute.readonly",
                        "https://www.googleapis.com/auth/cloud.useraccounts.readonly",
                        "https://www.googleapis.com/auth/devstorage.read_only",
                        "https://www.googleapis.com/auth/logging.write",
                        "https://www.googleapis.com/auth/monitoring.write"
                    ]
                }
            ],
            "start_restricted": False,
        }

        compute_client = compute_v1.InstancesClient()
        operation = compute_client.insert(project=self.project_id, zone=self.zone, instance_resource=instance_body)
        time.sleep(5)
        result = operation.result()
        time.sleep(10)
        self.step.genInfo("EdgeConnect Instance Data")
        self.step.genInfo(instance_body)
        self.step.genInfo("Instance %s created." % self.instance_name)

    def getExternalIp(self):
        """
        Gets the external IP address of the EdgeConnect once deployed

        :param:

        :return external_ip: External IP of the EdgeConnect
        """

        self.step.genStep("Get External IP Address of ECOS using from GCP")
        compute_client = compute_v1.InstancesClient()
        instance = compute_client.get(project=self.project_id, zone=self.zone, instance=self.instance_name)
        external_ip = instance.network_interfaces[0].access_configs[0].nat_i_p
        self.step.genInfo("IP of EdgeConnect: %s" % str(external_ip))
        return external_ip

    def resetPassword(self, hostname):
        """
        Establishes an SSH Connection to the EdgeConnect and resets the default password

        :param hostname: External IP of the EdgeConnect

        :return:
        """

        os.system("sudo chmod 400 " + self.key_file)
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        try:
            ssh.connect(hostname=hostname, username=self.ssh_username, key_filename=self.key_file)
            channel = ssh.invoke_shell()
            time.sleep(1)
            channel.send("yes\n")

            commands = ['enable', 'configure terminal', 'username admin password ' + self.ecos_password, 'username monitor password ' + self.ecos_password]


            time.sleep(1)
            channel.recv(9999)
            channel.send("\n")
            time.sleep(1)

            for command in commands:
                channel.send(command + "\n")
                while not channel.recv_ready():
                    time.sleep(3)
                time.sleep(3)
                output = channel.recv(9999)
                logger.info(output.decode('utf-8'))
                time.sleep(0.1)
            channel.close()

        finally:
            ssh.close()

        self.step.genInfo("Password Reset Successful. New Password: %s" % self.ecos_password)

    def getLatestBuild(self):
        """
        Gets the latest build of the EdgeConnect for the current ECOS Version

        :param:

        :return latest_build_num: Latest build number for current EdgeConnect version
        """
        self.step.genStep("Get latest build of ECOS in current version")
        resp = urllib.request.urlretrieve(self.base_url)
        with open(resp[0]) as f:
            content = f.readlines()
        patt = re.compile("image\-" + "\d+\.\d+\.\d+\.\d+_\d+" + "\.img")
        matches = patt.findall(str(content))
        unique_matches = list(set(matches))
        unique_matches.sort()
        os.system("rm -rf %s" % resp[0])
        prefix = self.ver
        if (self.ver == "trunk"):
            prefix = ("0.0.0.0")

        patt = re.compile("^image\-" + prefix.replace(".", "\\."))
        matchedBuild = []
        for build in unique_matches:
            if (patt.match(build) is not None):
                matchedBuild.append(build)
        matched_build = [0, '', 0, '']
        for x in matchedBuild:
            # version = '<redacted-ip>_77356'
            version = x.replace('image-', '').replace('.img', '')
            # v1 = '<redacted-ip>'
            v1 = version.split('_')[0]
            # v2 = 77356
            v2 = int(version.split('_')[1])
            # v3 = ['8', '1', '9', '11']
            v3 = str(v1).split('.')
            # v4 = 8010911
            v4 = int(v3[0]) * 1000000 + int(v3[1]) * 10000 + int(v3[2]) * 100 + int(v3[3])
            # matched_build = [8010911, '<redacted-ip>', 77356, '<redacted-ip>_77365']
            if v4 >= matched_build[0]:
                matched_build[0] = v4
                matched_build[1] = v1
                if v2 >= matched_build[2]:
                    matched_build[2] = v2
                matched_build[3] = v1 + '_' + str(v2)

        if matched_build[3] != '':
            latest_build = matched_build[3]
            self.step.genInfo("Latest version of GMS is %s" % latest_build)
            return latest_build

    def ecosUpgradePreparation(self, hostname, latest_build):
        """
        Prepare for the EdgeConnect deployment by downloading the EdgeConnect Image for the latest build and copying the Image file to the EdgeConnect

        :param hostname: External IP Of EdgeConnect
        :param latest_build: Latest build of the EdgeConnect to be downloaded

        :return:
        """
        image_url = ("http://" + lab_credentials.get('ip_2170') + "/builds/latest/image-") + latest_build + ".img"
        image_name = image_url.split("/")[-1]
        os.system("curl " + image_url + " -o " + image_name)
        image_name_path = os.path.abspath(os.getcwd()) + "/" + image_name
        os.system("sudo chmod 400 " + self.key_file)
        os.system("scp -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no -i %s %s admin@%s:/var/opt/tms/images/" % (self.key_file, image_name_path, hostname))
        self.step.genInfo("Image copied to ECOS successfully")

    def ecosUpgradeInstallation(self, hostname, latest_build):
        """
        Establishes a connection to the EdgeConnect via SSH nad installs the new image

        :param hostname: External IP Of EdgeConnect
        :param latest_build: Latest build of the EdgeConnect to be installed

        :return:
        """
        self.step.genStep("Connect to ECOS via SSH and install new ECOS version.")

        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname=hostname, username=self.ssh_username, key_filename=self.key_file)
        channel = ssh.invoke_shell()
        time.sleep(1)
        channel.send("yes\n")
        commands = ['enable', 'configure terminal', 'write memory']

        time.sleep(1)
        channel.recv(9999)
        channel.send("\n")
        time.sleep(1)

        for command in commands:
            channel.send(command + "\n")
            while not channel.recv_ready():
                time.sleep(3)
            time.sleep(3)
            output = channel.recv(9999)
            logger.info(output.decode('utf-8'))
            time.sleep(0.1)

        command = "image install scp://admin:" + self.ecos_password + ("@" + lab_credentials.get('ip_2727') + "/var/opt/tms/images/image-") + latest_build + ".img"
        channel.send(command + "\n")
        wait_time = 300
        count = 0
        command = "show image status"
        while count < wait_time:
            channel.send(command + "\n")
            while not channel.recv_ready():
                time.sleep(3)
            op = channel.recv(9999)
            output = op.decode('utf-8')
            logger.info(output)
            if "The image file is not found" in output or "FAIL:" in output:
                self.step.genInfo("Unable to find image file at url: " + "image-" + latest_build + ".img")
                break
            if "Installed the boot image successfully" in output:
                time.sleep(10)
                self.step.genInfo("Image upgradation successful.")
                self.step.genStep("Rebooting the appliance.")
                channel.send("boot system next\n")
                channel.send("write memory\n")
                channel.send("reboot\n")
                time.sleep(300)
                break
            else:
                logger.info("Waiting for the message 'Installed the boot image successfully'")
                time.sleep(30)
                count = count + 30

    def verifyUpgrade(self, hostname, latest_build):
        """
        Verifies whether the EdgeConnect has been upgraded to the correct version and also checks if the EdgeConnect service is up and running.

        :param hostname: External IP Of EdgeConnect
        :param latest_build: Latest build of the EdgeConnect to be downloaded

        :return:
        """
        self.step.genStep("Connect to ECOS via SSH and verify version and server status.")
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        try:
            ssh.connect(hostname=hostname, username=self.ssh_username, key_filename=self.key_file)
            channel = ssh.invoke_shell()
            time.sleep(1)
            channel.send("yes\n")

            commands = ['enable', 'configure terminal']

            time.sleep(1)
            channel.recv(9999)
            channel.send("\n")

            for command in commands:
                channel.send(command + "\n")
                while not channel.recv_ready():
                    time.sleep(3)
                time.sleep(3)
                output = channel.recv(9999)
                logger.info(output.decode('utf-8'))
                time.sleep(0.1)


            channel.send("show version\n")
            while not channel.recv_ready():
                time.sleep(3)
            time.sleep(3)
            op = channel.recv(9999)
            output = op.decode('utf-8')
            logger.info(output)
            if latest_build in output:
                self.step.genInfo("Upgraded")
            time.sleep(0.1)

            channel.close()

        finally:
            ssh.close()

    def deleteInstance(self):
        """
        Deletes the EdgeConnect Instance

        :param:

        :return:
        """
        self.step.genStep("Delete EdgeConnect Instance")
        compute_client = compute_v1.InstancesClient()
        operation = compute_client.delete(project=self.project_id, zone=self.zone, instance=self.instance_name)
        result = operation.result()
        self.step.genInfo("Instance deleted")

    def deleteFirewall(self):
        """
        Deletes the Firewall Rule

        :param:

        :return:
        """
        self.step.genStep("Delete Firewall")
        compute_client = compute_v1.FirewallsClient()
        operation = compute_client.delete(project=self.project_id, firewall=self.firewall_name)
        result = operation.result()
        self.step.genInfo("Firewall deleted")

    def gcpDeploymentEcosTemp(self):
        """
        Calls the required functions to perform end-to-end EdgeConnect deployment

        :param:

        :return:
        """
        self.setUp()
        self.createFirewall()
        self.createEcosInstance()
        hostname = self.getExternalIp()
        self.resetPassword(hostname=hostname)
        latest_build = self.getLatestBuild()
        self.ecosUpgradePreparation(hostname=hostname, latest_build=latest_build)
        self.ecosUpgradeInstallation(hostname=hostname, latest_build = latest_build)
        self.verifyUpgrade(hostname=hostname, latest_build=latest_build)
        self.deleteInstance()
        self.is_instance_deleted = True
        self.deleteFirewall()
        self.is_firewall_deleted = True

    def tearDown(self):
        try:
            os.system("rm " + self.path + "/*.img")
            if not self.is_instance_deleted:
                self.step.genWarning("Instance deletion was not successful in the testcase. Deleting the instance now in tearDown.")
                self.deleteInstance()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            if not self.is_firewall_deleted:
                self.step.genWarning("Firewall deletion was not successful in the testcase. Deleting the firewall now in tearDown.")
                self.deleteFirewall()