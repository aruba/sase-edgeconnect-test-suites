import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vrf_static_route_subsh,
    pytest.mark.test_27_vrf_cfd_65931_static_NH_route_not_removed_correctly
]
class test27VrfCfd65931StaticNhRouteNotRemovedCorrectly(SystemVxoaVRFStaticRouteSubshTemp, TestCase):
    """
    VXOA-65931:         TE-1053 Automation for VXOA-65931: Customer has an interface and NH config on static route - route not removed correctly.

    author:             Pavan

    Category/group:     systemtest_vrf_static_route_subsh,test_27_vrf_cfd_65931_static_NH_route_not_removed_correctly
    Feature:            Route redistribution,Static Route
    CFD:                VXOA-65931 and TE-1053
    Keywords:           VRF Support for Static Routes and Subnet Sharing
    Supported version:  NA

    Topology:
    =======
                       _________                                       _________
                      |        |                                      |        |------------------[Next Hop for static route]VR5
                      |  ECVA  |                                      |  ECVB  |
                      |        | [sdwan peer]------ WANEM ------------|        |------------------[BGP Peer]VR6
                      |________|                                      |________|
                                                                          |
                                                                          |
                                                                          |
                                                                         VR8
                                                                     [OSPF Peer]
    Issue:
    ======
    NH config on static route - route not removed correctly.

    Steps
    ===========
    1.NH and interface are configured on a static route.
    2.NH reachable, route should be up, and should be advertised to bgp/ospf peers and subnet shared to remote sp peers.
    3.NH goes unreachable, route should be down, and should NOT be advertised to bgp/ospf peers and NOT subnet shared to remote sp peers.
    4.NH reachable again, route should be up, and should be advertised to bgp/ospf peers and subnet shared to remote sp peers.
    5.NH interface is removed, route should be down and withdraw from bgp/ospf peers and remote sp peers.
    6.NH interface is restored, route should be up and advertised to bgp/ospf peers and remote sp peers.

    """
    def init(self):
        self.interfaces_cfd = [self.sp1_intf_to_default_vrf_vr, self.sp1_intf_to_red_vrf_vr, self.sp1_intf_to_blue_vrf_vr]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.vrfs_cfd = ["Default", "Default", "Default"]
        self.zones_cfd = ["Default", "Default", "Default"]
        self.labels_cfd = ["None", "None", "None"]
        self.fwmodes_cfd = ['AllowAll', 'AllowAll', 'AllowAll']

        self.vrfs = [self.default_vrf, self.red_vrf, self.blue_vrf]
        self.zones = ["Default", "Default", "Default"]

        self.vr_asn = 100
        self.sp1_asn = 100

        self.static_route_cfd = self.drive_data['static_route_cfd']
        self.vr_names = ['VR5', 'VR6', 'VR8']
        self.vrs = createSpecificVRInfo(vr_names=self.vr_names)

        self.rtr_id_sp = self.sp1_lo2_ip
        self.rtr_id_vr = self.vr_lbk_ips[0][2]
        self.ospf_pr_id = 100
        self.ospf_wildcard_mask24 = '0.0.0.255'
        self.ospf_wildcard_mask32 = '0.0.0.0'
        self.ospf_area_vr = 0
        self.ospf_area_sp = '0.0.0.0'

        ip, mask = self.get_intf_ip_mask(self.sp1, "lan3")
        self.default_vrf_vr_intf_to_sp1_nw = self.derive_nw_from_ip_mask(ip=ip, mask=mask)
        self.default_vrf_vr_intf_to_sp1_nw = self.default_vrf_vr_intf_to_sp1_nw.split("/")[0]


        self.vr_ospf_config = {
            'process_id': self.ospf_pr_id,
            'router_id': self.rtr_id_vr,
            'redistribute': [],
            'networks': [
                [self.default_vrf_vr_intf_to_sp1_nw, self.ospf_wildcard_mask24, self.ospf_area_vr],
                [self.rtr_id_sp, self.ospf_wildcard_mask32, self.ospf_area_vr]
            ]
        }


        self.interfaces = {}
        self.labels = {}
        self.vrfs_new= {}
        for sp in self.sps:
            self.interfaces[sp['name']] = self.drive_data['%s_dep_interfaces' % sp['name']]
            self.labels[sp['name']] = self.drive_data['%s_dep_labels' % sp['name']]
            self.vrfs_new[sp['name']] = self.drive_data['%s_dep_vrfs' % sp['name']]
        self.zones = self.drive_data['dep_zones']
        self.fwmodes = self.drive_data['dep_fwmodes']

        self.subnet = self.static_route_cfd[0].split("/")[0]

        self.default_rtmap_ospf_json = {"default_rtmap_to_ospf": {
            "map_type": "ospf-out", "prio": {
                "65515": {"set": {"action": "permit"},
                          "match": {"src_proto": "subshare"}, "comment": "", "gms_marked": False, "enabled": True},
                "65505": {"set": {"action": "permit"},
                          "match": {"src_proto": "local"}, "comment": "", "gms_marked": False, "enabled": True},
                "65535": {"set": {"action": "deny"},
                          "match": {"src_proto": "bgp"}, "comment": "", "gms_marked": False, "enabled": True}}}}


    def test_27_vrf_cfd_65931_static_NH_route_not_removed_correctly(self):

        #MOVE all Lan interfaces to deauflt segment, setup wud ve created them under different but we want them in same.
        self.update_deployment_profile_vrf(self.sps[1], interfaces=self.interfaces_cfd, label_update=None, only_vrf_update=True,
                                           vrfs=self.vrfs_cfd,zone_update=True, zones=self.zones_cfd,
                                           fwmode_update=True, fwmodes=self.fwmodes_cfd)

        self.step.genStep("sleep for some time")
        time.sleep(150)

        self.step.genStep("Configure loopback interfaces on appliances for default segment")
        for i, vrf in enumerate([self.default_vrf, self.default_vrf, self.default_vrf]):
            lbk_name = "lo%s" % i
            ip = eval("self.sp1_lo%s_ip" % i)
            self.config_loopback_on_sp(self.sp1, loopback_name=lbk_name, ip=ip, mask=32, vrf=vrf)

        self.step.genStep("Configure loopback interfaces on VRs")
        for i in range(len(self.vrs)):
            self.disable_vr_paging(self.vrs[i]["vr_sess"])
            for j in range(1):
                self.config_loopback_on_vr(self.vrs[i]['vr_sess'], lback_name="lo%s" % j,
                                           lback_ip=self.vr_lbk_ips[j][i])

        self.step.genStep("Configure static routes on VRs to reach loopback ip (rtr id) of appliance")
        cmd_list1 = ['conf t',
                     'ip route %s 255.255.255.255 %s' % (self.sp1_lo0_ip, self.sp1_intf_to_default_vrf_vr_ip),
                     'exit']
        cmd_list2 = ['conf t', 'ip route %s 255.255.255.255 %s' % (self.sp1_lo1_ip, self.sp1_intf_to_red_vrf_vr_ip), 'exit']
        cmd_list3 = ['conf t', 'ip route %s 255.255.255.255 %s' % (self.sp1_lo2_ip, self.sp1_intf_to_blue_vrf_vr_ip), 'exit']
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=cmd_list1)
        self.config_vr(self.vrs[1]['vr_sess'], cmd_list=cmd_list2)
        self.config_vr(self.vrs[2]['vr_sess'], cmd_list=cmd_list3)

        self.step.genStep("Configure static route on appliance to reach loopback ip of VRs")
        self.create_static_route(self.sp1, subnet=self.vr_lbk_ips[0][0] + "/32",
                                 nhop=self.default_vrf_vr_intf_to_sp1_ip, vrf=self.default_vrf)
        self.create_static_route(self.sp1, subnet=self.vr_lbk_ips[0][1]+"/32",
                                 nhop=self.red_vrf_vr_intf_to_sp1_ip, vrf=self.default_vrf)
        self.create_static_route(self.sp1, subnet=self.vr_lbk_ips[0][2]+"/32",
                                 nhop=self.blue_vrf_vr_intf_to_sp1_ip, vrf=self.default_vrf)

        self.step.genStep("Configure static route %s on appliance TO ADVERTISE" % self.static_route_cfd[0])
        self.create_static_route(self.sp1, subnet=self.static_route_cfd[0], nhop=self.static_route_cfd[1],
                                 interface=self.static_route_cfd[2])

        self.step.genStep("Configure bgp on VR-6")
        self.config_bgp_on_vr(self.vrs[1]['vr_sess'], rtr_id=self.vr_lbk_ips[0][1], neighbor=self.sp1_lo1_ip,
                              asn=self.vr_asn, remote_asn=self.sp1_asn)

        self.step.genStep("Configure bgp on appliance %s in vrf %s" % (self.sp1['name'], self.vrfs[0]))
        default_vrf_bgp_config = {'rtr_id': self.sp1_lo1_ip, 'asn': self.sp1_asn}
        self.config_bgp_on_sp(self.sp1, vrfname=self.vrfs[0], **default_vrf_bgp_config)

        self.step.genStep("Configure bgp neighbour on appliance %s for vrf %s" % (self.sp1['name'], self.vrfs[1]))
        default_vrf_bgp_nbr_config = {'n_ip': self.vr_lbk_ips[0][1], 'lcl_interface': 'lo1',
                                      'remote_as': self.vr_asn,
                                      'rtmap_inbound': self.default_bgp_rtmap_in,
                                      'rtmap_outbound': self.default_bgp_rtmap_out}
        self.config_bgp_neighbor_on_sp(self.sp1, vrfname=self.vrfs[0], **default_vrf_bgp_nbr_config)

        self.step.genStep("Configure OSPF on appliance %s" % self.sp1['name'])
        self.ConfigOSPF_rtmap(self.sp1, self.default_rtmap_ospf_json)
        self.enable_ospf_sp(self.sp1, segment=self.default_vrf, rtr_id=self.sp1_lo2_ip,
                            redist_map=self.default_ospf_rtmap)
        self.add_ospf_area_sp(self.sp1, segment=self.default_vrf, area=self.ospf_area_sp)
        self.config_ospf_intfs_sp(self.sp1, self.sp1_intf_to_blue_vrf_vr, segment=self.default_vrf)

        self.step.genStep("Configure OSPF on VR8")
        self.config_ospf_vr(self.vrs[2]['vr_sess'], config=self.vr_ospf_config)

        self.step.genStep("sleep for some time")
        time.sleep(120)

        self.step.genStep("Verify presence of advertised static route = %s in vrf = %s on appliance = %s"
                          % (self.static_route_cfd[0], self.vrfs[0], self.sp2['name']))
        subnet_found = self.verify_subnet(self.sp2, self.static_route_cfd[0], vrf=self.vrfs[0])
        assert_true(subnet_found,"subnet " + self.static_route_cfd[0] + " was NOT found on vrf = " + self.vrfs[
                        0] + " Expected Results: Present | Actual Results: Not Present")
        self.step.genStep("Expected Results: Present | Actual Results: Present")

        self.step.genStep("Verify static route is advertised in vrf %s on BGP Peer VR-6" % (self.vrfs[0]))
        subnet_found = self.verify_subnet_on_vr(self.vrs[1]['vr_sess'], subnet=self.subnet, table="bgp")
        assert_true(subnet_found, "Static route not found on VR-6 , "
                                  "Expected Results: Present | Actual Results: Not Present")
        self.step.genStep("Expected Results: Present | Actual Results: Present")

        self.step.genStep("Verify static route is advertised in vrf %s on OSPF Peer VR-8" % (self.vrfs[0]))
        subnet_found = self.verify_subnet_on_vr(self.vrs[2]['vr_sess'], subnet=self.subnet, table="ospf")
        assert_true(subnet_found, "Static route not found on VR-8 , "
                                  "Expected Results: Present | Actual Results: Not Present")
        self.step.genStep("Expected Results: Present | Actual Results: Present")

        self.step.genStep("Bring interface down on VR-5 so that the static IP NH becomes unreachable")
        self.bounce_vr_intf(self.vrs[0]['vr_sess'])
        self.step.genStep("sleep for some time")
        time.sleep(120)

        self.step.genStep("Verify absence of advertised static route = %s in vrf = %s on appliance = %s"
                          % (self.static_route_cfd[0], self.vrfs[0], self.sp2['name']))
        subnet_found = self.verify_subnet(self.sp2, self.static_route_cfd[0], vrf=self.vrfs[0])
        assert_false(subnet_found,"subnet " + self.static_route_cfd[0] + " was found on vrf = " + self.vrfs[
                        0] + "CFD not Fixed, Expected Results: Not Present | Actual Results: Present")
        self.step.genStep("Expected Results: Not Present | Actual Results: Not Present")

        self.step.genStep("Verify static route is NOT advertised in vrf %s on BGP Peer VR-6" % (self.vrfs[0]))
        subnet_found = self.verify_subnet_on_vr(self.vrs[1]['vr_sess'], subnet=self.subnet, iterations=10, table="bgp")
        assert_false(subnet_found, "Static route Found on BGP Peer, CFD not Fixed ,"
                                   "Expected Results: Not Present | Actual Results: Present")
        self.step.genStep("Expected Results: Not Present | Actual Results: Not Present")

        self.step.genStep("Verify static route is NOT advertised in vrf %s on OSPF Peer VR-8" % (self.vrfs[0]))
        subnet_found = self.verify_subnet_on_vr(self.vrs[2]['vr_sess'], subnet=self.subnet, iterations=10, table="ospf")
        assert_false(subnet_found, "Static route Found on OSPF Peer, CFD not Fixed,"
                                   " Expected Results: Not Present | Actual Results: Present")
        self.step.genStep("Expected Results: Not Present | Actual Results: Not Present")

        self.step.genStep("Bring interface back up online on VR-5 so that the static IP NH becomes Reachable again")
        self.bounce_vr_intf(self.vrs[0]['vr_sess'],shutdown=False)
        self.step.genStep("sleep for some time")
        time.sleep(120)

        self.step.genStep("Verify presence of advertised static route = %s in vrf = %s on appliance = %s"
                          % (self.static_route_cfd[0], self.vrfs[0], self.sp2['name']))
        subnet_found = self.verify_subnet(self.sp2, self.static_route_cfd[0], vrf=self.vrfs[0])
        assert_true(subnet_found,"subnet " + self.static_route_cfd[0] + " was NOT found on vrf = " + self.vrfs[
                        0] + " Expected Results: Present | Actual Results: Not Present")
        self.step.genStep("Expected Results: Present | Actual Results: Present")

        self.step.genStep("Verify static route is advertised in vrf %s on BGP Peer VR-6 " % (self.vrfs[0]))
        subnet_found = self.verify_subnet_on_vr(self.vrs[1]['vr_sess'], subnet=self.subnet, table="bgp")
        assert_true(subnet_found, "Static route not found on VR-6, "
                                  "Expected Results: Present | Actual Results: Not Present")
        self.step.genStep("Expected Results: Present | Actual Results: Present")

        self.step.genStep("Verify static route is advertised in vrf %s on OSPF Peer VR-8" % (self.vrfs[0]))
        subnet_found = self.verify_subnet_on_vr(self.vrs[2]['vr_sess'], subnet=self.subnet, table="ospf")
        assert_true(subnet_found, "Static route not found on VR-8,"
                                  " Expected Results: Present | Actual Results: Not Present")
        self.step.genStep("Expected Results: Present | Actual Results: Present")

        self.step.genStep("Remove interface ECVB so that the static IP NH becomes unReachable")
        self.nh_intf_add_remove()
        self.step.genStep("sleep for some time")
        time.sleep(120)

        self.step.genStep("Verify absence of advertised static route = %s in vrf = %s on appliance = %s"
                          % (self.static_route_cfd[0], self.vrfs[0], self.sp2['name']))
        subnet_found = self.verify_subnet(self.sp2, self.static_route_cfd[0], vrf=self.vrfs[0])
        assert_false(subnet_found,"subnet " + self.static_route_cfd[0] + " was found on vrf = " + self.vrfs[
                        0] + " CFD not Fixed,Expected Results: Not Present | Actual Results: Present")
        self.step.genStep("Expected Results: Not Present | Actual Results: Not Present")

        self.step.genStep("Verify static route is NOT advertised in vrf %s on BGP Peer VR-6" % (self.vrfs[0]))
        subnet_found = self.verify_subnet_on_vr(self.vrs[1]['vr_sess'], subnet=self.subnet, iterations=10, table="bgp")
        #try:
        assert_false(subnet_found, "Static route Found on BGP Peer, Unexpected result may be due to JIRA VXOA-69229, "
                                   " Expected Results: Not Present | Actual Results: Present")
        self.step.genStep("Expected Results: Not Present | Actual Results: Not Present")
        # except Exception as e:
        #     self.step.genWarning("Exception: %s " % e)
        #     self.step.genStep("Unexpected result may be due to JIRA VXOA-69229, please check if it is fixed")

        self.step.genStep("Verify static route is  NOT advertised in vrf %s on OSPF Peer VR-8" % (self.vrfs[0]))
        subnet_found = self.verify_subnet_on_vr(self.vrs[2]['vr_sess'], subnet=self.subnet, iterations=10, table="ospf")
        #try:
        assert_false(subnet_found, "Static route Found on OSPF Peer,Unexpected result may be due to JIRA VXOA-69229, "
                               "Expected Results: Not Present | Actual Results: Present")
        self.step.genStep("Expected Results: Not Present | Actual Results: Not Present")
        # except Exception as e:
        #     self.step.genWarning("Exception: %s " % e)
        #     self.step.genStep("Unexpected result may be due to JIRA VXOA-69229, please check if it is fixed")

        self.step.genStep("restore and Bring interface back up online on VR-5 so that the static IP NH becomes Reachable again")
        self.nh_intf_add_remove(action="restore")
        self.step.genStep("sleep for some time")
        time.sleep(150)

        self.step.genStep("Verify presence of advertised static route = %s in vrf = %s on appliance = %s"
                          % (self.static_route_cfd[0], self.vrfs[0], self.sp2['name']))
        subnet_found = self.verify_subnet(self.sp2, self.static_route_cfd[0], vrf=self.vrfs[0])
        assert_true(subnet_found,"subnet " + self.static_route_cfd[0] + " was NOT found on vrf = " + self.vrfs[
                        0] + " Expected Results: Present | Actual Results: Not Present")
        self.step.genStep("Expected Results: Present | Actual Results: Present")

        self.step.genStep("Verify static route is advertised in vrf %s on BGP Peer VR-6 " % (self.vrfs[0]))
        subnet_found = self.verify_subnet_on_vr(self.vrs[1]['vr_sess'], subnet=self.subnet, table="bgp")
        assert_true(subnet_found, "Static route not found on VR-6,"
                                  " Expected Results: Present | Actual Results: Not Present")
        self.step.genStep("Expected Results: Present | Actual Results: Present")

        self.step.genStep("Verify static route is advertised in vrf %s on OSPF Peer VR-8" % (self.vrfs[0]))
        subnet_found = self.verify_subnet_on_vr(self.vrs[2]['vr_sess'], subnet=self.subnet, table="ospf")
        assert_true(subnet_found, "Static route not found on VR-8, "
                                  "Expected Results: Present | Actual Results: Not Present")
        self.step.genStep("Expected Results: Present | Actual Results: Present")

    def nh_intf_add_remove(self,action="remove"):
        if action == "remove":
            self.step.genStep("Removing the NH interface")
            cmd = """
no system router rtr3 
"""
        elif action == "restore":
            self.step.genStep("Restoring the NH interface")
            cmd = """
system router rtr3 create interface lan1 lan
system router rtr3 ip """+self.tb_para['ecvb-lan1']+""" /24 nexthop """+self.tb_para['VR5-G1']+""" vlan 0
system router rtr3 ip """+self.tb_para['ecvb-lan1']+""" inbound-max-bw 0
system router rtr3 ip """+self.tb_para['ecvb-lan1']+""" outbound-max-bw 0
system router rtr3 ip """+self.tb_para['ecvb-lan1']+""" security-mode 0
system router rtr3 ip """+self.tb_para['ecvb-lan1']+""" segment 0
system router rtr3 ip """+self.tb_para['ecvb-lan1']+""" target-in-thres 95.000000000
system router rtr3 ip """+self.tb_para['ecvb-lan1']+""" target-out-thres 95.000000000
system router rtr3 ip """+self.tb_para['ecvb-lan1']+""" zone 0
    """
        for line in cmd.splitlines():
            output = self.spsessions[0].execute(line)

    def delete_static_routes_vr(self):
        self.step.genStep("Unconfigure static routes on VRs")
        static_route_list = ["no ip route "+self.sp1_lo0_ip+" 255.255.255.255", "no ip route "+self.sp1_lo1_ip+" 255.255.255.255", "no ip route "+self.sp1_lo2_ip+" 255.255.255.255"]
        for i in range(len(self.vrs)):
            cmd_list = ['conf t',static_route_list[i], "do write memory","end"]
            self.config_vr(self.vrs[i]['vr_sess'], cmd_list=cmd_list)


    def ConfigOSPF_rtmap(self, appliance, data):
        self.step.genInfo(data)
        o = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, data, appliance)
        logging.info("{}".format(o))
        return True

    def tearDown(self):
        self.step.genStep("Tear Down : ")
        self.delete_static_routes_vr()
        self.delete_static_routes(self.sp1)
        self.nh_intf_add_remove(action="restore")
        self.step.genStep("Restore loopback interfaces on appliances to original segments")
        for i, vrf in enumerate([self.default_vrf, self.red_vrf, self.blue_vrf]):
            lbk_name = "lo%s" % i
            ip = eval("self.sp1_lo%s_ip" % i)
            self.config_loopback_on_sp(self.sp1, loopback_name=lbk_name, ip=ip, mask=32, vrf=vrf)
        self.unconfig_bgp_neighbor_on_sp(self.sp1)
        self.unconfig_bgp_on_sp(self.sp1)
        self.disable_ospf(self.sp1)
        self.remove_redistribution_map(self.sp1)
        for i in range(1,3):
            self.unconfig_ospf_vr(self.vrs[i]['vr_sess'])
            self.unconfig_bgp_on_vr(self.vrs[i]['vr_sess'])
            
        self.step.genStep("Restore deployment profiles")
        for sp in self.sps:
            self.update_deployment_profile_vrf(sp, interfaces=self.interfaces[sp['name']], label_update=True,
                                               labels=self.labels[sp['name']], vrfs=self.vrfs_new[sp['name']],
                                               zone_update=True, zones=self.zones,
                                               fwmode_update=True, fwmodes=self.fwmodes)
        self.step.genStep("sleep for some time")
        time.sleep(150)

