import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_temp import SystemVxoaIPv6SegmentationTemp


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_passthrough,
    pytest.mark.test_22_ipv6_wan_intf_allowall_2_ipv4_sub_intf_passthrough_traffic_fwmode_hardenand_allowall_vlan
]
class Test_22_ipv6_wan_intf_allowall_2_ipv4_sub_intf_passthrough_traffic_fwmode_hardenand_allowall_vlan(SystemVxoaIPv6SegmentationTemp,TestCase,):
    """
     VXOA-:wan0 interface with ipv6 address. Add a 2 vlan sub-interface with ipv4 address with fwmode as allowall/harden
    Description: Verifying that the default Firewall setting is harden for wan0 interface and
    verify that the sub-interface is also allowall/harden.
    Ping the wan0 and wan0.1/2 from wanem and verify that ping fails
    Supported Version: <redacted-ip>+
    author: Jkumar

    steps:
        1.Configure static ipv6 and 2 ipv4 vlan sub interface.
        2.verify the fwmode is harden on the wan0 and allowall/harden wan0.1/2 interface.
        3.Configure vlan interface on wnaem.
        4.Send the ping traffic and verify that ping fails for harden and works for allowall.
    """

    def setUp(self):
        self.init()
        self.step.genInfo("take a backup of the deployment profile")
        self.app1_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.deep_app1_deployment = copy.deepcopy(self.app1_deployment)
        self.app2_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.deep_app2_deployment = copy.deepcopy(self.app2_deployment)
        self.ecva_wan0_ipv6 = self.tb_params["ECVA-WAN0-V6"]
        self.mask = 24
        self.ifname = 'wan0'
        self.ecva_wan0_ipv6_next_hop = self.tb_params["ECVA-WAN0-V6-NEXTHOP"]
        self.mask_ipv6 = 64
        wanems = unittest_globals.UnitTestGlobals.getTestbed().WEs()
        self.src_wanem_name = wanems[0]['name']
        self.label = "MPLS1"
        self.wanem1_sess = createWanemCliSession()
        self.sub_intf_id = "eth1.1"
        self.vlan = 1
        self.flow_ips = [self.tb_params["WANEM1-ETH1-V6"]]
        self.ecva_wan0_1_ipv4 = self.ipv4_intf_address[0]
        self.ecva_wan0_1_ipv4_next_hop = self.ipv4_intf_address[1]
        self.ecva_wan0_2_ipv4 = self.ipv4_intf_address_1[0]
        self.ecva_wan0_2_ipv4_next_hop = self.ipv4_intf_address_1[1]
        self.sub_intf_id_2 = "eth1.2"
        self.vlan_2 = 2
        self.flow_ips = [self.tb_params["WANEM1-ETH1-V6"]]
        self.flow_ips_1 = [self.tb_params["TGA1-ETH1"], self.tb_params["TGB1-ETH1"]]
        self.interfaces = [self.ifname]
        self.sub_interfaces = [
            {"phy_interface": "wan0",
             "vrf": "Default",
             "label": self.label,
             "fwmode": "Harden",
             "zone": "Default",
             "vlan": 1}]


    def test_22_ipv6_wan_intf_allowall_2_ipv4_sub_intf_passthrough_traffic_fwmode_hardenand_allowall_vlan(self):
        self.config_static_ip_on_wan_intf(self.sps[0], self.ecva_wan0_ipv6,self.mask_ipv6, self.ecva_wan0_ipv6_next_hop,
                                          self.app1_deployment,self.ifname)
        self.add_sub_interface(self.sps[0], self.ifname, self.ecva_wan0_1_ipv4, vlan=self.vlan, mask=self.mask,
                               wanNexthop=self.ecva_wan0_1_ipv4_next_hop, update_dep={}, zone_update=False)
        self.add_sub_interface(self.sps[0], self.ifname, self.ecva_wan0_2_ipv4, vlan= self.vlan_2, mask=self.mask,
                               wanNexthop=self.ecva_wan0_2_ipv4_next_hop, update_dep={}, zone_update=False)
        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False, fwmode_update=True, fwmodes=['Harden'],
                                           interfaces=[self.interfaces[0]], sub_int_update=True,
                                           sub_interfaces=self.sub_interfaces,label_update=True, labels=[self.label])

        time.sleep(180)
        self.verify_fw_mode_on_interface(self.sps[0], self.ifname, "AllowAll")
        self.verify_fw_mode_on_interface(self.sps[0], self.ifname, "Harden",
                                         intf_id=1)
        self.verify_fw_mode_on_interface(self.sps[0], self.ifname, "AllowAll",
                                         intf_id=2)
        self.config_sub_int_on_tg_or_wanem(self.wanem1_sess, self.ecva_wan0_1_ipv4_next_hop, self.sub_intf_id,
                                           action="add", vlan=self.vlan)
        self.config_sub_int_on_tg_or_wanem(self.wanem1_sess, self.ecva_wan0_2_ipv4_next_hop, self.sub_intf_id_2,
                                           action="add", vlan=self.vlan_2)
        #ping the wan0 and wan0:1 ip address
        self.sendallIPv6Traffic(src_type='wanem',dst_type='sp', src= self.src_wanem_name , dst=self.sps[0],
                                wanem_ip=self.flow_ips[0],ping_sp=True, dst_ip=self.ecva_wan0_ipv6)
        self.validate_ping_traffic()
        self.sendallTraffic(src_type='wanem', dst_type='sp', src=self.src_wanem_name, dst=self.sps[0],
                            wanem_ip=self.ecva_wan0_1_ipv4_next_hop, ping_sp=True, dst_ip=self.ecva_wan0_1_ipv4)
        self.validate_ping_traffic(connection_expected=False)
        self.sendallTraffic(src_type='wanem', dst_type='sp', src=self.src_wanem_name, dst=self.sps[0],
                            wanem_ip=self.ecva_wan0_2_ipv4_next_hop, ping_sp=True, dst_ip=self.ecva_wan0_2_ipv4)
        self.validate_ping_traffic()





    def tearDown(self):
        try:
            self.config_sub_int_on_tg_or_wanem(self.wanem1_sess, self.ecva_wan0_1_ipv4_next_hop, self.sub_intf_id,
                                               action="del", vlan=self.vlan)
            self.config_sub_int_on_tg_or_wanem(self.wanem1_sess, self.ecva_wan0_2_ipv4_next_hop, self.sub_intf_id_2,
                                                  action="del", vlan=self.vlan_2)
            self.restore_deployment()
            appliancePostBySp(RestURL.DEPLOYMENT, self.deep_app2_deployment, self.sps[1])

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.removeBIO()
            self.abortTraffic(only_source=True)








