import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_59131,
    pytest.mark.bgp_cfd_nonvrf
]
class test_vxoa_59131(SystemVxoaBGPCFD, TestCase):
    '''
    VXOA-60367: TE-767 VXOA-59131 SP appliance sharing routes to BGP Peer even when BGP outbound route map does not permit it VXOA-59131.
    author: rbaranwal
    Steps:
    1.	Configure EBGP session between ECV(ECVA and ECVB) appliances and Cisco VR.
    2.	ECVB appliance - configured BGP community as 200:100
    3. On ECVA, EBGP routes were subnet shared from ECVB appliance with community 200:10
    4. On ECVA appliance below was configured on BGP outbound policy.
    Follow the above steps, repeat the above test cases in AS:10, AS:100, AS:1000.
    also need to make sure that a route with ASN:X000 does not match ASN:X0 in the rule.
    '''
    def init(self):
        self.conf_comm_tag = '100:10'
        self.comm_tag_iters = ['100:10', '100:1', '100:100', '100:200', '100:300', '100:400', '100:500', '100:600',
                               '100:1000', '200:1', '200:10', '200:100', '200:1000']
        self.priority = '5'
        self.bgp_default=self.drive_data['Bgp_default']
        self.bgp_red = self.drive_data['Bgp_red']
        self.sp_ix_d = int(self.bgp_default[0])
        self.vr_ix_d = int(self.bgp_default[1])
        self.sp_ix_r = int(self.bgp_red[0])
        self.vr_ix_r = int(self.bgp_red[1])
        self.appliance_config = {'asn': '100', 'rtr_id': (lab_credentials.get('ip_0013'))}
        self.bgp_config_neigh_appliance = {"remote_as": 200, 'n_ip': self.tb_params[self.bgp_default[3]],
                                           'type': 'branch', 'rtmap_inbound': 'default_rtmap_bgp_inbound_br',
                                           'rtmap_outbound': 'default_rtmap_bgp_outbound_br'}
        self.bgp_config_vr = ['router bgp 200', ' bgp log-neighbor-changes',
                              'redistribute connected', 'redistribute static',
                              'neighbor {} remote-as 100'.format(self.tb_params[self.bgp_default[2]]), 'exit', 'exit']
        self.remote_appliance_config={'asn':'300','rtr_id':(lab_credentials.get('ip_0120'))}
        self.bgp_config_neigh_remote_appliance={"remote_as": 400,'n_ip' : self.tb_params[self.bgp_red[3]],
                                                'type': 'branch', 'rtmap_inbound' : 'default_rtmap_bgp_inbound_br',
                                                'rtmap_outbound' : 'default_rtmap_bgp_outbound_br'}
        self.bgp_config_remote_vr = ['router bgp 400', ' bgp log-neighbor-changes',
                                     'redistribute connected', 'redistribute static',
                                     'neighbor {} remote-as 300'.format(self.tb_params[self.bgp_red[2]]),
                                     'exit', 'exit']
        self.routemap_new_rules = {
            "default_rtmap_bgp_outbound_br": {
                "map_type": "bgp-outbound",
                "prio": {
                    self.priority: {"set": {"action": "permit"},
                                    "match": {"comm_flt": self.conf_comm_tag, "src_proto": "ss-bgp"},
                                    "comment": "", "gms_marked": False, "enabled": True
                                    },
                    "65495": {"set": {"action": "deny"}, "match": {"src_proto": "ss-bgp"},
                              "comment": "", "gms_marked": False, "enabled": True},
                    "65535": {"set": {"action": "deny"}, "match": {"src_proto": "bgp"},
                              "comment": "", "gms_marked": False, "enabled": True}
                }
            }
        }
        b = self.drive_data['Bgp_red_learned_nw_appliance']
        self.bgp_learned_route_remote_sp = '.'.join(self.tb_params[b[0]].split('.')[0:-1]) + '.0/' + b[1]

    def test_vxoa_59131(self):
        self.step.genStep("Clear BGP configuration on VR")
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.clear_bgp(VR=self.vrs[self.vr_ix_r])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_r])
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d], '')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r], '')
        self.step.genStep("Configure BGP on Appliance %s" % self.sps[self.sp_ix_d]['name'])
        self.configbgp(self.sps[self.sp_ix_d], **self.appliance_config)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_d], **self.bgp_config_neigh_appliance)
        self.step.genStep("Configure BGP on VR %s" % self.vrs[self.vr_ix_d]['name'])
        self.ConfigVR(self.bgp_config_vr, VR=self.vrs[self.vr_ix_d])
        self.show_vr_config(self.vrs[self.vr_ix_d])
        self.step.genStep("Configure BGP on Appliance %s" % self.sps[self.sp_ix_r]['name'])
        self.configbgp(self.sps[self.sp_ix_r], **self.remote_appliance_config)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_r], **self.bgp_config_neigh_remote_appliance)
        self.step.genStep("Configure BGP on VR %s" % self.vrs[self.vr_ix_r]['name'])
        self.ConfigVR(self.bgp_config_remote_vr, VR=self.vrs[self.vr_ix_r])
        self.show_vr_config(self.vrs[self.vr_ix_r])
        self.step.genStep("Configure bgp with community tag %s" % self.conf_comm_tag)
        self.allowBGPRedistribute()
        self.enableSubnetSharing(sps=[self.sps[self.sp_ix_d]])
        self.step.genStep("Configure community tag for advertised bgp routes on appliance ecvb")
        self.enableSubnetSharingSps(sps=[self.sps[self.sp_ix_r]], add_local_communities=True, local_communities=self.conf_comm_tag, add_local_metric=50)
        self.removeBIO()
        self.set_label()
        logging.info('Wait 60 sec for config push')
        time.sleep(60)
        self.update_deployment_profile(self.sps[0])
        self.update_deployment_profile(self.sps[1])
        self.createBIO()
        self.applyBIO()
        time.sleep(60)
        for comm_tag in self.comm_tag_iters:
            self.step.genStep("Configure default_rtmap_bgp_outbound_br rule with community tag %s allowed" % comm_tag)
            self.routemap_new_rules['default_rtmap_bgp_outbound_br']['prio'][self.priority]['match']['comm_flt'] = comm_tag
            self.add_bgp_out_map_rules()
            # BGP routes with matching community tag will only be allowed
            time.sleep(40)
            if comm_tag == self.conf_comm_tag:
                assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d], self.bgp_learned_route_remote_sp), "%s not present on VR" % self.bgp_learned_route_remote_sp)
            else:
                assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_d], self.bgp_learned_route_remote_sp, retry=2), "%s present on VR" % self.bgp_learned_route_remote_sp)

        self.conf_comm_tag = '100:60'
        self.comm_tag = '100:6000'
        self.step.genStep("Configure bgp with community tag %s" % self.conf_comm_tag)
        self.enableSubnetSharingSps(sps=[self.sps[self.sp_ix_r]], add_local_communities=True, local_communities=self.conf_comm_tag,
                                 add_local_metric=50)
        self.step.genStep("Configure default_rtmap_bgp_outbound_br rule with community tag %s allowed" % self.comm_tag)
        self.routemap_new_rules['default_rtmap_bgp_outbound_br']['prio'][self.priority]['match']['comm_flt'] = self.comm_tag
        self.add_bgp_out_map_rules()
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_d], self.bgp_learned_route_remote_sp))

    def add_bgp_out_map_rules(self, sp=None):
        if sp is None:
            sp = self.sps[0]
        self.bgp_out_maps_orig = applianceGetBySp(RestURL.ROUTE_REDIST_MAP_BGP_OUT, sp)
        bgp_out_maps = copy.deepcopy(self.bgp_out_maps_orig)
        for key in self.routemap_new_rules:
            for rule in self.routemap_new_rules[key]['prio']:
                bgp_out_maps[key]['prio'][rule] = self.routemap_new_rules[key]['prio'][rule]
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_BGP_OUT, bgp_out_maps, sp)

    def allowBGPRedistribute(self):
        self.step.genStep("Allow BGP Routes redistribution on each appliance.")
        for spsession in self.spsessions:
            spsession.execute("rtmap default_rtmap_to_subsh 65525 set setstr action:permit")
            spsession.execute("rtmap default_rtmap_to_subsh 65535 set setstr action:permit")

    def enableSubnetSharingSps(self, sps=None, add_local_lan=True, add_local_wan=True, add_local_metric=0, rtmap_to_subshare="default_rtmap_to_subsh",
                                     add_local_communities=False, local_communities="", local_asn_filter=False):
        self.step.genStep("Enabling Subnet sharing for all SPs")
        if sps is None:
            sps = self.sps
        self.beyond90 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0386')))
        if self.beyond90:
            subnet_data = {"auto_subnet": {"self": True, "vrf": { "0" : {"add_local_lan": True, "add_local_wan": True, "add_local_metric": add_local_metric,
                                                                         "rtmap_to_subshare": "default_rtmap_to_subsh", "add_local_communities": add_local_communities,
                                                                         "local_communities": local_communities, "local_asn_filter": local_asn_filter}}}}
        else:
            subnet_data = {"auto_subnet": {"add_local_lan": True, "add_local_wan": True,
                                           "add_local_metric": add_local_metric,
                                           "rtmap_to_subshare": "default_rtmap_to_subsh",
                                           "add_local_communities": add_local_communities,
                                           "local_communities": local_communities,
                                           "local_asn_filter": local_asn_filter}}
        list(map(lambda x: appliancePostBySp(RestURL.SYSTEM, subnet_data, x), sps))
        self.step.genInfo("Subnet sharing enabled for all SPs")

    def tearDown(self):
        self.step.genStep("Clear BGP configuration on VR")
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.clear_bgp(VR=self.vrs[self.vr_ix_r])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_r])
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d], '')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r], '')
        self.routemap_new_rules = {
            "default_rtmap_bgp_outbound_br": {
                "map_type": "bgp-outbound",
                "prio": {
                    "65495": {"set": {"action": "allow"}, "match": {"src_proto": "ss-bgp"},
                              "comment": "", "gms_marked": False, "enabled": True},
                    "65535": {"set": {"action": "allow"}, "match": {"src_proto": "bgp"},
                              "comment": "", "gms_marked": False, "enabled": True}
                }
            }
        }
        self.add_bgp_out_map_rules()
        self.enableSubnetSharingSps(sps=[self.sps[self.sp_ix_r]], add_local_communities=True,
                                    local_communities='', add_local_metric=50)
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
