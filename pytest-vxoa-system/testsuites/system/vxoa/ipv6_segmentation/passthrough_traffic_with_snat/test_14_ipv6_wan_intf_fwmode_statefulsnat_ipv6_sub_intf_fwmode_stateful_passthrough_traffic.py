import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_temp import SystemVxoaIPv6SegmentationTemp


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_passthrough,
    pytest.mark.test_14_ipv6_wan_intf_fwmode_statefulsnat_ipv6_sub_intf_fwmode_stateful_passthrough_traffic
]
class Test_14_ipv6_wan_intf_fwmode_statefulsnat_ipv6_sub_intf_fwmode_stateful_passthrough_traffic(SystemVxoaIPv6SegmentationTemp,TestCase,):
    """
    VXOA-:wan0 interface with ipv6 address. Add a sub-interface with ipv6 address with fwmode as stateful+snat
    Description: Verifying that the default Firewall setting is stateful+snat for wan0 interface and
    verify that the sub-interface is also stateful+snat.
    Ping the wan0 and wan0:1 from wanem and verify that ping fails
    Supported Version: <redacted-ip>+
    author: Jkumar

    steps:
        1.Configure static ipv6 and ipv6 alias sub interface.
        2.verify the fwmode is stateful+snat on the wan0 and wan0:1 interface.
        3.Configure alias interface on wnaem.
        4.Send the ping traffic and verify that ping fails.
    """

    def setUp(self):
        self.init()
        self.step.genInfo("take a backup of the deployment profile")
        self.app1_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.deep_app1_deployment = copy.deepcopy(self.app1_deployment)
        self.ecva_wan0_ipv6 = self.tb_params["ECVA-WAN0-V6"]
        self.mask = 64
        self.ifname = 'wan0'
        self.ecva_wan0_1_ipv6 = self.ipv6_intf_address[0]
        self.ecva_wan0_ipv6_next_hop = self.tb_params["ECVA-WAN0-V6-NEXTHOP"]
        self.ecva_wan0_1_ipv6_next_hop = self.ipv6_intf_address[1]
        self.mask_ipv6 = 64
        wanems = unittest_globals.UnitTestGlobals.getTestbed().WEs()
        self.src_wanem_name = wanems[0]['name']
        # tgs_name = [src_tgs_name]
        # tgs = createSpecificTgInfos(tgs_name, 'full')
        self.wanem1_sess = createWanemCliSession()
        self.sub_intf_id = "eth1.1"
        self.vlan = 1
        self.flow_ips = [self.tb_params["WANEM1-ETH1-V6"]]
        self.interfaces = [self.ifname]
        self.sub_interfaces = [
            {"phy_interface": "wan0",
             "vrf": "Default",
             "label": "None",
             "fwmode": "StatefulSNAT",
             "zone": "Default",
             "vlan": 0}]
        self.alias_intf_id = "1"



    def test_14_ipv6_wan_intf_fwmode_statefulsnat_ipv6_sub_intf_fwmode_stateful_passthrough_traffic(self):
        self.config_static_ip_on_wan_intf(self.sps[0], self.ecva_wan0_ipv6,self.mask, self.ecva_wan0_ipv6_next_hop,
                                          self.app1_deployment,self.ifname)
        self.add_sub_interface(self.sps[0], self.ifname, self.ecva_wan0_1_ipv6, mask=self.mask_ipv6,
                               wanNexthop=self.ecva_wan0_1_ipv6_next_hop, update_dep={}, zone_update=False)
        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False, fwmode_update=True, fwmodes=['StatefulSNAT'],
                                           interfaces=[self.interfaces[0]])
        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False, fwmode_update=True, fwmodes=['StatefulSNAT'],
                                           interfaces=[self.interfaces[0]], sub_int_update=True,
                                           sub_interfaces=self.sub_interfaces)
        time.sleep(60)
        self.verify_fw_mode_on_interface(self.sps[0], self.ifname, "StatefulSNAT")
        self.verify_fw_mode_on_interface(self.sps[0], self.ifname, "StatefulSNAT",
                                         intf_id=1)
        self.config_alais_intf_on_tg_wanem(self.wanem1_sess, self.ecva_wan0_1_ipv6_next_hop, self.alias_intf_id,
                                           action="add", ipv4=False)
        #ping the wan0 and wan0:1 ip address
        self.sendallIPv6Traffic(src_type='wanem',dst_type='sp', src= self.src_wanem_name , dst=self.sps[0],
                                wanem_ip=self.flow_ips[0],ping_sp=True, dst_ip=self.ecva_wan0_ipv6)
        self.validate_ping_traffic(connection_expected=False)
        self.sendallIPv6Traffic(src_type='wanem', dst_type='sp', src=self.src_wanem_name, dst=self.sps[0],
                            wanem_ip=self.ecva_wan0_1_ipv6_next_hop, ping_sp=True, dst_ip=self.ecva_wan0_1_ipv6)
        self.validate_ping_traffic(connection_expected=False)



    def tearDown(self):
        try:
            self.config_alais_intf_on_tg_wanem(self.wanem1_sess, self.ecva_wan0_1_ipv6_next_hop, self.alias_intf_id,
                                               action="del", ipv4=False)
            self.restore_deployment()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.abortTraffic(only_source=True)








