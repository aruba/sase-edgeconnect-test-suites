import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from templates.vxoa.system_vxoa_dhcp_relay_per_vrf_temp import SystemVxoaDhcpRelayPerVrfTemp

pytestmark = [
    pytest.mark.dhcp_relay_with_suboptions,
    pytest.mark.test_14_dhcp_relay_with_common_dhcp_server_verify_reboot
]

class Test14DhcpRelayCommonDhcpServerVerifyReboot(SystemVxoaDhcpRelayPerVrfTemp, DhcpHelpers, TestCase):
    """
    Steps:
        1. Change interface in management Services Section
        2. Configure DHCP Relay
        3. Send DHCP Request
        4. Verify Packet Data on ECVB
        5. Reboot the appliances
        6. verify DHCP again

    author: vikas
    Category/group:DHCP Relay
    Feature: DHCP Relay
    CFD: ESW-110
    Supported version: 9.5.x

    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tb_components = ApMgmGlobals.getTestbed().testbed['components']
        self.tg_names = self.get_tgs(self.tb_components)
        self.tgs_info = createSpecificTgInfos(self.tg_names, params_match_rule='full')
        self.sps = ApMgmGlobals.getallAppliance()
        self.segment = self.drive_data['segment_used']
        self.interface_used=self.drive_data['interface'][1]
        self.client_tg_hostname = self.drive_data['client_tg'][0]
        self.allspsessions = []
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.allspsessions.append(app_sess)
        self.ecvb_session = self.allspsessions[1]
        self.filename= self.drive_data['filename'][0]
        self.dhcp_relay_ip = self.tb_para['ECVA-LAN0']

    def test_14_dhcp_relay_with_common_dhcp_server_verify_reboot(self):
        self.step.genStep(f"Change the interface from any to {self.interface_used} in management services")
        self.ChangeInterfaceMgmtService(self.sps[0], self.interface_used)
        time.sleep(10)
        self.step.genStep("Configure DHCP Relay with sub-option 1 and 5 with common dhcp server")
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.interface_data={self.interface_used:self.tb_para['WINDOWS-ETH1']}
        self.setupDHCPRelayWithSubOptions(json_data=json_data,interface=self.interface_data,appliance=self.sps[0],per_segment=False,option82=True,suboption1=True,suboption5=True,suboption10=True,suboption11=True,suboption151=True,suboption152=True)
        time.sleep(15)
        self.step.genStep(f"Send dhcp request from {self.client_tg_hostname} and get tcpdump")
        self.tga_sess=[]
        for i in self.tgs_info:
            if self.client_tg_hostname == i['name']:
                self.tga_sess=i['tgsess']
        self.dhcp_discover_data=self.GetTcpdumpData(app_sess=self.ecvb_session,tg_sess=self.tga_sess,filename=self.filename,suboption11=True,dhcp_relay_ip=self.dhcp_relay_ip)
        self.step.genStep("Verify that suboptions are present in tcpdump data or not")
        self.VerifySubOption(suboption1=True,suboption5=True,suboption10=True,suboption11=True,suboption151=True,suboption152=True,tcpdump_data=self.dhcp_discover_data)
        self.ReleaseDHCPip(self.tga_sess)
        self.step.genStep("Waiting for Appliance Reboot")
        self.reboot_appliances()
        self.ecvb_session = self.allspsessions[1]
        self.tgs_info = createSpecificTgInfos(self.tg_names, params_match_rule='full')
        self.tga_sess = []
        for i in self.tgs_info:
            if self.client_tg_hostname == i['name']:
                self.tga_sess = i['tgsess']
        self.dhcp_discover_data = self.GetTcpdumpData(app_sess=self.ecvb_session, tg_sess=self.tga_sess,
                                                      filename=self.filename, suboption11=True,dhcp_relay_ip=self.dhcp_relay_ip)
        self.step.genStep("Verify that suboptions are present in tcpdump data or not")
        self.VerifySubOption(suboption1=True, suboption5=True, suboption10=True, suboption11=True, suboption151=True,
                             suboption152=True, tcpdump_data=self.dhcp_discover_data)

    def tearDown(self):
        self.step.genStep("Remove the config")
        self.ChangeInterfaceMgmtService(self.sps[0], self.drive_data['interface'][0])
        self.RemoveDHCPRealyConfig(interface=self.interface_used,sps=self.sps[0])
        self.ReleaseDHCPip(self.tga_sess)
