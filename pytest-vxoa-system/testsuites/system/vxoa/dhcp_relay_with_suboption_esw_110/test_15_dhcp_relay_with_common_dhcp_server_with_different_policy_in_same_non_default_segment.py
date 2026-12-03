import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from templates.vxoa.system_vxoa_dhcp_relay_per_vrf_temp import SystemVxoaDhcpRelayPerVrfTemp

pytestmark = [
    pytest.mark.dhcp_relay_with_suboptions,
    pytest.mark.test_15_dhcp_relay_with_common_dhcp_server_with_different_policy_in_same_non_default_segment
]

class Test15DhcpRelayCommonDhcpServerWithDiffPolicySameNonDefaultSegment(SystemVxoaDhcpRelayPerVrfTemp, DhcpHelpers, TestCase):
    """
    Steps:
        1.Add a new segment & Change the segment on appliance ECVA and ECVB on lan0 Segment to Red
        2.Add DNAT Rule & Firewall Zone Policies
        3. Enable Local Lan & Wan Subnet Sharing
        4.Change interface in management Services Section
        5. Configure DHCP Relay with all suboptions and use append as policy under option 82
        6. Verify the IP assignment,renew & data packets with appropriate info
        7. Configure DHCP Relay with all suboptions and use forward as policy under option 82
        8. Verify the IP assignment,renew & data packets with appropriate info
        9.Configure DHCP Relay with all suboptions and use replace as policy under option 82
        10. Verify the IP assignment,renew & data packets with appropriate info
        11. Configure DHCP Relay with all suboptions and use discard as policy under option 82
        12. Verify the IP assignment,renew & data packets with appropriate info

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
        self.mgmt_services_interface=self.drive_data['interface'][1]
        self.client_tg_hostname = self.drive_data['client_tg'][0]
        self.ecvb_session = ApplianceSession(self.sps[1])
        self.filename= self.drive_data['filename'][0]
        self.policy_list=self.drive_data['policy_list']
        self.ecva_lan0_subnet=self.get_network_address(self.tb_para['ECVA-LAN0'],'24')
        self.ecvb_lan0_subnet = self.get_network_address(self.tb_para['ECVB-LAN0'],'24')
        self.dhcp_relay_suboption_init()
        self.dhcp_relay_ip = self.tb_para['ECVA-LAN0']

    def test_15_dhcp_relay_with_common_dhcp_server_with_different_policy_in_same_non_default_segment(self):
        self.step.genStep(f"Add a new segment : {self.segment[0]}")
        self.add_segments(self.segment)
        self.step.genStep("Change the segment of ECVA & ECVB")
        self.update_deployment_profile_vrf(sp=self.sps[0], only_vrf_update=True, vrfs=self.segment, zones=['Default'],
                                           interfaces=['lan0'], fwmodes=['Allow All'], labels=['None'])
        self.update_deployment_profile_vrf(sp=self.sps[1],only_vrf_update=True,vrfs=self.segment,zones=['Default'],interfaces=['lan0'],fwmodes=['Allow All'],labels=['None'])

        self.step.genStep("Add DNAT Rule")
        self.addIntersegment_DNAT(src_segment=self.segment[0], dst_segment=self.segment[0], dst_ip=self.ecvb_lan0_subnet)
        self.addIntersegment_DNAT(src_segment=self.segment[0], dst_segment=self.segment[0], dst_ip=self.ecva_lan0_subnet)

        self.step.genStep("Add firewall Zone Policies")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default",
                                   src_segment=self.segment[0], dst_segment=self.segment[0], action="allow")

        self.step.genStep("Enable local lan and wan subnet advertisement ")
        for i in self.sps:
            self.nepk_id = self.getApplianceID(i['name'])
            self.enable_locan_lan_wan_subnet(nepk=self.nepk_id)
        self.step.genStep(f"Change the interface to {self.interface_used} in management services")
        self.ChangeInterfaceMgmtService(self.sps[0], self.mgmt_services_interface)
        time.sleep(10)
        self.step.genStep(f"Configure DHCP Relay with all sub-option with common dhcp server with {self.policy_list[0]} Policy")
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.interface_data={self.interface_used:self.tb_para['WINDOWS-ETH1']}
        self.setupDHCPRelayWithSubOptions(json_data=json_data,interface=self.interface_data,appliance=self.sps[0],per_segment=False,option82=True,suboption1=True,suboption5=True,suboption10=True,suboption11=True,suboption151=True,suboption152=True,policy=self.policy_list[0])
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

        self.step.genStep(f"Configure DHCP Relay with all sub-option with common dhcp server with {self.policy_list[1]} Policy")
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.interface_data={self.interface_used:self.tb_para['WINDOWS-ETH1']}
        self.setupDHCPRelayWithSubOptions(json_data=json_data,interface=self.interface_data,appliance=self.sps[0],per_segment=False,option82=True,suboption1=True,suboption5=True,suboption10=True,suboption11=True,suboption151=True,suboption152=True,policy=self.policy_list[1])
        time.sleep(15)
        self.step.genStep(f"Send dhcp request from {self.client_tg_hostname} and get tcpdump")
        self.tgs_info = createSpecificTgInfos(self.tg_names, params_match_rule='full')
        self.tga_sess=[]
        for i in self.tgs_info:
            if self.client_tg_hostname == i['name']:
                self.tga_sess=i['tgsess']
        self.dhcp_discover_data=self.GetTcpdumpData(app_sess=self.ecvb_session,tg_sess=self.tga_sess,filename=self.filename,suboption11=True,dhcp_relay_ip=self.dhcp_relay_ip)

        self.step.genStep("Verify that suboptions are present in tcpdump data or not")
        self.VerifySubOption(suboption1=True,suboption5=True,suboption10=True,suboption11=True,suboption151=True,suboption152=True,tcpdump_data=self.dhcp_discover_data)
        self.ReleaseDHCPip(self.tga_sess)

        self.step.genStep(f"Configure DHCP Relay with all sub-option with common dhcp server with {self.policy_list[2]} Policy")
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.interface_data={self.interface_used:self.tb_para['WINDOWS-ETH1']}
        self.setupDHCPRelayWithSubOptions(json_data=json_data,interface=self.interface_data,appliance=self.sps[0],per_segment=False,option82=True,suboption1=True,suboption5=True,suboption10=True,suboption11=True,suboption151=True,suboption152=True,policy=self.policy_list[2])
        time.sleep(15)
        self.step.genStep(f"Send dhcp request from {self.client_tg_hostname} and get tcpdump")
        self.tgs_info = createSpecificTgInfos(self.tg_names, params_match_rule='full')
        self.tga_sess=[]
        for i in self.tgs_info:
            if self.client_tg_hostname == i['name']:
                self.tga_sess=i['tgsess']
        self.dhcp_discover_data=self.GetTcpdumpData(app_sess=self.ecvb_session,tg_sess=self.tga_sess,filename=self.filename,suboption11=True,dhcp_relay_ip=self.dhcp_relay_ip)

        self.step.genStep("Verify that suboptions are present in tcpdump data or not")
        self.VerifySubOption(suboption1=True,suboption5=True,suboption10=True,suboption11=True,suboption151=True,suboption152=True,tcpdump_data=self.dhcp_discover_data)
        self.ReleaseDHCPip(self.tga_sess)

        self.step.genStep(f"Configure DHCP Relay with all sub-option with common dhcp server with {self.policy_list[3]} Policy")
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.interface_data={self.interface_used:self.tb_para['WINDOWS-ETH1']}
        self.setupDHCPRelayWithSubOptions(json_data=json_data,interface=self.interface_data,appliance=self.sps[0],per_segment=False,option82=True,suboption1=True,suboption5=True,suboption10=True,suboption11=True,suboption151=True,suboption152=True,policy=self.policy_list[3])
        time.sleep(15)
        self.step.genStep(f"Send dhcp request from {self.client_tg_hostname} and get tcpdump")
        self.tgs_info = createSpecificTgInfos(self.tg_names, params_match_rule='full')
        self.tga_sess=[]
        for i in self.tgs_info:
            if self.client_tg_hostname == i['name']:
                self.tga_sess=i['tgsess']
        self.dhcp_discover_data=self.GetTcpdumpData(app_sess=self.ecvb_session,tg_sess=self.tga_sess,filename=self.filename,suboption11=True,dhcp_relay_ip=self.dhcp_relay_ip)

        self.step.genStep("Verify that suboptions are present in tcpdump data or not")
        self.VerifySubOption(suboption1=True,suboption5=True,suboption10=True,suboption11=True,suboption151=True,suboption152=True,tcpdump_data=self.dhcp_discover_data)

    def tearDown(self):
        self.step.genStep("Remove the config")
        self.ChangeInterfaceMgmtService(self.sps[0], self.drive_data['interface'][0])
        self.RemoveDHCPRealyConfig(interface=self.interface_used,sps=self.sps[0])
        self.deleteIntersegment_DNAT(segment=self.segment[0])
        self.step.genStep("Remove the segment changes on ECVA & ECVB")
        self.update_deployment_profile_vrf(sp=self.sps[0], only_vrf_update=True, vrfs=['Default'], zones=['Default'],
                                           interfaces=['lan0'], fwmodes=['Allow All'], labels=['None'])
        self.update_deployment_profile_vrf(sp=self.sps[1], only_vrf_update=True, vrfs=['Default'], zones=['Default'],
                                           interfaces=['lan0'], fwmodes=['Allow All'], labels=['None'])
        self.ReleaseDHCPip(self.tga_sess)