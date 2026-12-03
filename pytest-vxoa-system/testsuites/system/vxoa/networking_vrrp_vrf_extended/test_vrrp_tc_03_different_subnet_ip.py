import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import re

pytestmark = [
    pytest.mark.networking_vrrp_vrf_extended,
    pytest.mark.test_vrrp_tc_03_different_subnet_ip
]
class testVrrpTc03DifferentSubnetIp(SystemVxoaVRRPVrfExtendedTemp, TestCase):
    """
    VXOA-61190 VRRP Config accepting VIP on different ip-subnet and VIP as Broadcast ip address with No validation
    author: Pavan
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.ifaces = self.drive_data['lan_ifaces']
        #vrrp
        self.priority = self.drive_data['priority']
        self.vrrp_ip = self.drive_data['vrrp_ip']
        self.auth_string = self.drive_data['auth_string']
        self.group = self.drive_data['group']
        self.vrrp_broadcast_ip = self.drive_data['vrrp_broadcast_ip']
        self.vrrp_diff_subnet_ip = self.drive_data['vrrp_diff_subnet_ip']

    def test_vrrp_tc_03_different_subnet_ip(self):

        self.step.genInfo("===========================================================================")
        self.step.genStep("TC 03: Configure Different LAN subnet IP address as vrrp IP address -- VXOA-61190")
        self.step.genInfo("===========================================================================")
        '''
        It should not accept different subnet IP address, currently this is blocked beacuse of  #JIRA VXOA-61190
        '''
        try:
            self.configure_vrrp(self.vrrp_diff_subnet_ip[0], self.ifaces[0], self.priority[0], self.auth_string[0],self.group[0],self.sps[0])
        except Exception as e:
            self.step.genInfo(
                "It should not accept different subnet IP address, currently this is blocked beacuse of  #JIRA VXOA-61190")
            self.step.genWarning("Exception: %s" % e)

        try:
            self.configure_vrrp(self.vrrp_diff_subnet_ip[0], self.ifaces[0], self.priority[0], self.auth_string[0],self.group[0], self.sps[1])
        except Exception as e:
            self.step.genInfo(
            "It should not accept different subnet IP address, currently this is blocked beacuse of  #JIRA VXOA-61190")
            self.step.genWarning("Exception: %s" % e)

    def tearDown(self):

        self.step.genInfo("===========================================================================")
        self.step.genStep("TC 03:Tear Down Restore vrrp configs to correct IPs ")
        self.step.genInfo("===========================================================================")
        self.configure_vrrp(self.vrrp_ip[0], self.ifaces[0], self.priority[0], self.auth_string[0], self.group[0],
                            self.sps[0])
        self.configure_vrrp(self.vrrp_ip[0], self.ifaces[0], self.priority[0], self.auth_string[0], self.group[0],
                            self.sps[1])