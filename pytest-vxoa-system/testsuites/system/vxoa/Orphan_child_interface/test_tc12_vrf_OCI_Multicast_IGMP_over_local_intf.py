import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_orphan_child_interface_temp import SystemVrfOrphanChildInterfaceTemp


pytestmark = [
    pytest.mark.test_orphan_child_interface,
    pytest.mark.test_tc12_vrf_OCI_Multicast_IGMP_over_local_intf
]
class Test12VrfOCIMulticastPimIgmpIntf(SystemVrfOrphanChildInterfaceTemp, TestCase):
    """
    VXOA-71414: Testcase to orphan child interface for IGMP enabled interface
    testcase: 17
    Test steps:
    1. Enable Multicast on ecva2
    2. Add static router pointing to VR2-g1 interface
    3. Add static route on VR2 to reach PIM RP on ECVA2
    4. Configure G2 on VR2 as PIM register-source
    5. Enable multicast routing and configure rp on VR2
    6. Configure multicast pim and igmp on all interface of ECVA2
    7. Configure OSPF between g1 of VR2 and lan2 of ecva2
    8. Verify OSPF peer state is "FULL" on ecva2
    9. Verify multicast neighbor state on the ecva2
    10. Verify multicast routes wiht pim group and igmp group on ecva2 with source as *(Asterisk)
    11. Make lan2 interface down on ecva2
    12. Verify OSPF is down on ecva2, multicast neighbor should not found and * router will be absent on the ecva2
    13. Make lan2 interface up on ecva2
    14. Verify OSPF is up on ecva2, multicast neighbor should be up and * router will be absent on the ecva2
    15. clean up all the config in teardown
    Category/group: routing, interfaces
    author: Mayur Chavda
    Supported VXOA version: 9.4.1.x
    Feature: Orphan child interface
    """

    def init(self):
        self.sp_ospf_conf_data = [{'segment': self.default_segment,
                                   'sp': self.spa2,
                                   'rtr_id': self.sp_router_id_10[0],
                                   'area': self.ospf_area,
                                   'interface': 'lan2',
                                   'peer_ips': [self.tb_params['VR2-G1']],
                                   'neighbors_cnt': 1}]
        self.vr_names = [self.tb_components['VR2']['name']]
        self.spa2_intf_lan2 = self.dep_interfaces[5]
        self.vr_router_id = '.'.join(self.tb_params['ecva2-lan2'].split(".")[:3]) + ".100"
        self.vr_ospf_network = '.'.join(self.tb_params['ecva2-lan2'].split(".")[:3]) + ".0"
        self.mcast_group_pim = self.drive_data['mcast_group'][0]
        self.mcast_group_igmp = self.drive_data['mcast_group'][1]

    def test_tc12_vrf_OCI_Multicast_IGMP_over_local_intf(self):
        self.enable_multicast(sps=[self.spa2])
        nw_vr3_tga3 = '.'.join(self.tb_params['tga3-eth1'].split(".")[:3]) + ".0/24"
        self.step.genStep("Create static route on %s for TGA3" % self.spa2['name'])
        self.create_static_route(self.spa2, subnet=nw_vr3_tga3, vrf="Default",
                                 nhop=self.tb_params['VR2-G1'], interface='lan2')
        self.step.genStep("Create static route on VR3 to reach PIM RP on ECVA")
        self.configVRDisablePaging(self.vrs[0]["vr_sess"])
        cmd_list = ["conf t",
                    "ip route {} 255.255.255.255 {}".format(self.tb_params['ecva2-lan0'], self.tb_params['ecva2-lan2']),
                    "end", "write"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Configure G2 on VR2 as PIM register-source")
        cmd_list = ["conf t", "ip pim register-source G2", "end"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Enable multicast routing and configure rp on %s" % self.vr_names[0])
        cmd_list = ["conf t", "ip multicast-routing distributed", "interface g1", "ip pim sparse-mode",
                    "interface g2", "ip pim sparse-mode", "ip pim rp-address %s" % self.tb_params["ecva2-lan0"]]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Enable multicast and ECVA2-LAN0 (%s) as rp on %s and %s" %
                          (self.tb_params['ecva2-lan0'], self.spa2['name'], self.spa1['name']))
        self.config_multicast(sp=self.spa2, rp=self.tb_params['ecva2-lan0'], igmp=True,
                              intf_list=["lan2", "lan0", "wan0"])
        self.configOspfOnVr(vr_session=self.vrs[0]['vr_sess'], vr_router_id=self.vr_router_id,
                            network=self.vr_ospf_network)
        self.configOspfOnSp(self.sp_ospf_conf_data)
        self.verifyOspfNeighborsStateOnSp()
        self.verifyMulticastNeighborsStateOnSp(self.spa2, 'lan2', self.tb_params['VR2-G1'])
        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[0]['name'])
        route_list = [{'group': self.mcast_group_pim, 'source': '*', 'inIntf': ' ', 'outIntfList': 'lan2'},
                      {'group': self.mcast_group_igmp, 'source': '*', 'inIntf': ' ', 'outIntfList': 'lan0'}]
        self.verify_mcast_routes(self.spa2, route_list)
        self.down_interface(self.spa2, self.spa2_intf_lan2)
        data = self.getInterfaceStatus(self.spa2, self.spa2_intf_lan2)
        self.step.genInfo(data)
        self.verifyOspfNeighborsStateOnSp(ospf_neighbor_count=0)
        self.verifyMulticastNeighborsStateOnSp(self.spa2, 'lan2', self.tb_params['VR2-G1'], find=False)
        del route_list[1]
        self.verify_mcast_routes(self.spa2, route_list, status="absence")
        self.up_interface(self.spa2, self.spa2_intf_lan2)
        self.verifyOspfNeighborsStateOnSp()
        self.verifyMulticastNeighborsStateOnSp(self.spa2, 'lan2', self.tb_params['VR2-G1'])
        route_list = [{'group': self.mcast_group_pim, 'source': '*', 'inIntf': ' ', 'outIntfList': 'lan2'},
                      {'group': self.mcast_group_igmp, 'source': '*', 'inIntf': ' ', 'outIntfList': 'lan0'}]
        self.verify_mcast_routes(self.spa2, route_list)

    def tearDown(self):
        self.up_interface(self.spa2, self.spa2_intf_lan2)
        self.deleteOspfOnVr(self.vrs[0]['vr_sess'], ospf_id=100)
        self.removeOspfOnSp(self.sp_ospf_conf_data)
        self.unconfig_multicast(sp=self.spa2, rp=self.tb_params['ecva2-lan0'], intf_list=["lan2", "lan0", "wan0"])
        self.step.genStep("Delete above created static route from %s" % self.spa2['name'])
        self.delete_static_routes(self.spa2)
        self.step.genStep("Delete above created static route from VR3")
        cmd_list = ["conf t",
                    "no ip route {} 255.255.255.255 {}".format(self.tb_params['ecva2-lan0'],
                                                               self.tb_params['ecva2-lan2']),
                    "end"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Remove G2 on VR3 as PIM register-source")
        cmd_list = ["conf t", "no ip pim register-source G2", "end"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Disable multicast routing on %s" % self.vr_names[0])
        cmd_list = ["conf t", "no ip pim rp-address {}".format(self.tb_params["ecva2-lan0"]), "interface g1",
                    "no ip pim sparse-mode",
                    "interface g2", "no ip pim sparse-mode", "no ip multicast-routing distributed"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list=cmd_list)
        self.enable_multicast(sps=[self.spa2], enable=False)
