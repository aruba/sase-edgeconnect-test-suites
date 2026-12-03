import pytest

import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from templates.vxoa.system_vxoa_dhcp_relay_per_vrf_temp import SystemVxoaDhcpRelayPerVrfTemp

pytestmark = [
    pytest.mark.dhcp_relay_with_suboptions,
    pytest.mark.test_08_dhcp_relay_with_common_dhcp_server_different_combination_suboption_151_and_152
]

class Test08DhcpRelayCommonDhcpServerDiffCombiSubOption151and152(SystemVxoaDhcpRelayPerVrfTemp, DhcpHelpers, TestCase):
    """
    Steps:
        1. Change interface in management Services Section
        2. Configure DHCP Relay with suboption 151 & 152 enabled together
        3. Send DHCP Request
        4. Verify the packet data on ECVB
        5. Configure DHCP Relay with only suboption 151
        6. Send DHCP Request
        7. Verify the packet data on ECVB
        8. Configure DHCP Relay with only suboption 152
        9. Send DHCP Packet
        10.Verify the packet data on ECVB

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
        self.mgmt_services_interface=self.drive_data['interface'][0]
        self.client_tg_hostname = self.drive_data['client_tg'][0]
        self.ecvb_session = ApplianceSession(self.sps[1])
        self.filename= self.drive_data['filename'][0]
        self.dhcp_relay_ip = self.tb_para['ECVA-LAN0']

    def test_08_dhcp_relay_with_common_dhcp_server_different_combination_suboption_151_and_152(self):
        self.step.genStep(f"Change the interface from any to {self.interface_used} in management services")
        self.ChangeInterfaceMgmtService(self.sps[0], self.mgmt_services_interface)
        time.sleep(10)
        self.step.genStep("Configure DHCP Relay with sub-option 151 & sub-option 152 with common dhcp server")
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.interface_data={self.interface_used:self.tb_para['WINDOWS-ETH1']}
        self.setupDHCPRelayWithSubOptions(json_data=json_data,interface=self.interface_data,appliance=self.sps[0],per_segment=False,option82=True,suboption151=True,suboption152=True)
        time.sleep(15)
        self.step.genStep(f"Send dhcp request from {self.client_tg_hostname} and get tcpdump")
        self.tga_sess=[]
        for i in self.tgs_info:
            if self.client_tg_hostname == i['name']:
                self.tga_sess=i['tgsess']
        self.dhcp_discover_data=self.GetTcpdumpData(app_sess=self.ecvb_session,tg_sess=self.tga_sess,filename=self.filename,dhcp_relay_ip=self.dhcp_relay_ip)

        self.step.genStep("Verify that suboptions are present in tcpdump data or not")
        self.VerifySubOption(suboption151=True,suboption152=True,tcpdump_data=self.dhcp_discover_data)

        self.step.genStep("Configure DHCP Relay with only sub-option 151 with common dhcp server")
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.interface_data = {self.interface_used: self.tb_para['WINDOWS-ETH1']}
        self.setupDHCPRelayWithSubOptions(json_data=json_data, interface=self.interface_data, appliance=self.sps[0],
                                          per_segment=False, option82=True, suboption151=True)
        time.sleep(15)
        self.step.genStep(f"Send dhcp request from {self.client_tg_hostname} and get tcpdump")
        self.tgs_info = createSpecificTgInfos(self.tg_names, params_match_rule='full')
        self.tga_sess = []
        for i in self.tgs_info:
            if self.client_tg_hostname == i['name']:
                self.tga_sess = i['tgsess']
        self.dhcp_discover_data = self.GetTcpdumpData(app_sess=self.ecvb_session, tg_sess=self.tga_sess,
                                                      filename=self.filename,dhcp_relay_ip=self.dhcp_relay_ip)

        self.step.genStep("Verify that suboptions are present in tcpdump data or not")
        self.VerifySubOption(suboption151=True, tcpdump_data=self.dhcp_discover_data)

        self.step.genStep("Configure DHCP Relay with only sub-option 152 with common dhcp server")
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.interface_data = {self.interface_used: self.tb_para['WINDOWS-ETH1']}
        self.setupDHCPRelayWithSubOptions(json_data=json_data, interface=self.interface_data, appliance=self.sps[0],
                                          per_segment=False, option82=True, suboption152=True)
        time.sleep(60)
        self.step.genStep(f"Send dhcp request from {self.client_tg_hostname} and get tcpdump")
        self.tgs_info = createSpecificTgInfos(self.tg_names, params_match_rule='full')
        self.tga_sess = []
        for i in self.tgs_info:
            if self.client_tg_hostname == i['name']:
                self.tga_sess = i['tgsess']
        self.dhcp_discover_data = self.GetTcpdumpData(app_sess=self.ecvb_session, tg_sess=self.tga_sess,
                                                      filename=self.filename,dhcp_relay_ip=self.dhcp_relay_ip)

        self.step.genStep("Verify that suboptions are present in tcpdump data or not")
        self.VerifySubOption(suboption152=True, tcpdump_data=self.dhcp_discover_data)

    def tearDown(self):
        self.step.genStep("Remove the config")
        self.ChangeInterfaceMgmtService(self.sps[0], self.drive_data['interface'][0])
        self.RemoveDHCPRealyConfig(interface=self.interface_used,sps=self.sps[0])
        self.ReleaseDHCPip(self.tga_sess)