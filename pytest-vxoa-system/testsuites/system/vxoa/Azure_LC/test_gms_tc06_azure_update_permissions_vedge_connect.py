import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.gms.SystemOneClickAZURETemp import SystemOneClickAZURETemp
from functools import reduce


pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc06_azure_update_permissions_vedge_connect
]

class test_gms_tc06_azure_update_permissions_vedge_connect(SystemAzureLCTemp, TestCase):
    """
    Updating Permissions for vEdge Connect and Verify all IP addresses of Azure vEdge Connect

    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +

    STEPS:
    1. Collect all IP and MAC address from  Azure interfaces .
    2. Collect all VM details from Orchestrator Rest API.
    3. Compare all 12 entries of orchestrator and azure interfaces.
    4. Add a new SSH  and HTTPS security rule to a management security grp.
    5. Change  Cloud portal to "portal.example.com"
    6. Discover the appliance.
    7. Approve the appliance.
    8. Validate SSH login.
    9. Validate UI login to all appliances.
    10.Validate blocking of SSH login for admin/admin
    11.Validate blocking of UI login for admin/admin


    """

    def init(self):
        self.ssh_pub_key=self.drive_data['a_ssh_pub_key'][0]
        self.vm_name = self.drive_data['a_vm_instance1'][0]

    def test_gms_tc06_azure_update_permissions_vedge_connect(self):

        self.step.genStep("################# Starting Test Case %s #######################" % self._testMethodName)

        self.step.genStep("############### Collect all IP and MAC address from  Azure interfaces ##################")
        pubip = []
        privateip = []
        subnet = []
        vm = self.vm_name
        self.ocd = SystemOneClickAZURETemp()
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        # self.ocd.setUp()
        publiciplist = [self._getmgmtip(), self._getwanip()]
        privateandmaciplist = [self._getmgmtinf(), self._getwaninf(), self._getlaninf()]
        self.step.genInfo("Public IP list from Azure interfaces %s" % str(publiciplist))
        self.step.genInfo("Private and MAC IP list from Azure interfaces %s" % str(privateandmaciplist))

        orchestrator_ipdetails = self.verifyiplists()

        self.step.genInfo("Orchestrator IP details %s" % str(orchestrator_ipdetails))

        for i in range(0, len(publiciplist)):
            pubip.append(self.azure_get_vm_interface_publicip(publiciplist[i]))

        for i in range(0, len(privateandmaciplist)):
            privateip.append(self.azure_get_vm_interface_privateip(privateandmaciplist[i]))

        for i in range(0, 1):
            subnet.append(self.azure_get_vm_interface_subnet(vm[i]))

        self.step.genInfo("Azure instances public ip list %s" % str(pubip))
        self.step.genInfo("Azure instances private ip list and mac address %s" % str(privateip))
        self.step.genInfo("Azure instances subnet ip %s" % str(subnet))

        privateip = list(reduce(lambda x, y: x + y, privateip))

        subnet = list(subnet[0].values())
        subnet = list(set(subnet))

        allip = subnet + privateip + pubip

        logger.info(allip)
        logger.info(orchestrator_ipdetails)

        comman_elements = list(set(allip).intersection(set(orchestrator_ipdetails)))
        self.step.genInfo("verified ip lists %s" % str(comman_elements))

        self.step.genStep("############### Compare all 12 entries of orchestrator and azure interfaces #####"
                          "#############")
        if len(comman_elements) == 12:
            assert_true(True, "all ip`s are matching")
        else:
            assert_true(False, "ip`s not matching")


        self.create_sshsecuritygrp()
        self.create_https_securitygrp()

        public_ip=pubip[0]
        logger.info(public_ip)

        self.step.genStep("############### Change  Cloud portal to 'portal.example.com'##################")

        self.changespPortal(hostname=public_ip, username="admin", key_filename=self.azurevm_key)
        time.sleep(100)

        self.azure_get_vm_tag()
        tags=self.azure_get_vm_tag()
        logger.info(tags)

        self.step.genStep(" ################### Discovering the appliance #######################")
        self.discoverAppliance(site=tags)
        time.sleep(360)

        self.step.genStep(" ################### Approving the appliance #######################")
        self.appNepks = []
        nepk = self.approveAppliance()
        self.appNepks.append(nepk)
        time.sleep(30)

        self.step.genStep("########## Validating the blocking of admin/admin username and password ############")
        public_ip = self.approve_azureappliances()

        vm_ssh_client = self.ssh_login(hostname=public_ip[0], username='admin', password="<set-password>")
        if not vm_ssh_client:
            error_message = "Unable to establish ssh connection with Applinace IP: %s\n" % public_ip
            assert_true(False, error_message)
        chan = vm_ssh_client.invoke_shell()
        chan.send("en\n")
        chan.send("conf t\n")
        buf = ""
        while "(config) #" not in buf:
            output = chan.recv(9999).decode("utf-8")
            buf = buf + output
            self.step.genInfo(buf)
        self.ssh_logout(vm_ssh_client)

        logger.info(public_ip)
        time.sleep(80)

        self.step.genStep("########## Blocking  SSH login for admin/admin ################")
        vm_ssh_client = self.check_ssh_login(hostname=public_ip[0], username='admin', password=lab_credentials.get('lab_password'))
        if not vm_ssh_client:
            error_message = "Unable to establish ssh connection with Applinace IP: %s\n" % public_ip
            logger.info(error_message)

        self.step.genInfo(" Check HTTP Login into EC 2 Instances ")
        self.checkHttpsLogintoEC2instance(publicIP=public_ip[0])

        self.step.genInfo(" Successfully verified blocking of SSH and UI login for admin/admin ")

        self.step.genInfo(" Successfully verified all IP addresses of Azure vEdge Connect ")

        self.step.genStep("################## Ending test case: %s ################" % self._testMethodName)



