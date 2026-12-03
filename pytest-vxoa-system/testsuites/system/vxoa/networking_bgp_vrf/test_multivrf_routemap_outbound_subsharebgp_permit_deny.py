import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_multivrf_routemap_outbound_subsharebgp_permit_deny,
    pytest.mark.bgp_vrf,
    pytest.mark.bgp_phase2
]
class test_multivrf_routemap_outbound_subsharebgp_permit_deny(SystemVxoaBGPvrf, TestCase):
    def init(self):
        self.bgp_default=self.drive_data['Bgp_default']
        self.bgp_default2=self.drive_data['Bgp_default2']
        self.bgp_red=self.drive_data['Bgp_red']
        self.sp_ix_d=int(self.bgp_default[0])
        self.sp_ix_r=int(self.bgp_red[0])
        self.vr_ix_d=int(self.bgp_default[1])
        self.vr_ix_r=int(self.bgp_red[1])
        self.sp_ix_d2=int(self.bgp_default2[0])
        self.vr_ix_d2=int(self.bgp_default2[1])
        a=self.drive_data['Bgp_default_learned_nw_appliance']
        b=self.drive_data['Bgp_red_learned_nw_appliance']
        c=self.drive_data['Bgp_default_learned_nw_vr']
        d=self.drive_data['Bgp_red_learned_nw_vr']
        self.bgp_learned_route_default_sp='.'.join(self.tb_params[a[0]].split('.')[0:-1])+'.0/'+a[1]
        self.bgp_learned_route_red_sp='.'.join(self.tb_params[b[0]].split('.')[0:-1])+'.0/'+b[1]
        self.bgp_learned_route_default_vr='.'.join(self.tb_params[c[0]].split('.')[0:-1])+'.0/'+c[1]
        self.bgp_learned_route_red_vr='.'.join(self.tb_params[d[0]].split('.')[0:-1])+'.0/'+d[1]
        self.rtmap_out_default={'default_out' :{'map_type': 'bgp-outbound', 'prio': {'10': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'src_proto': 'ss-bgp'}}, '20': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'src_proto': 'local'}}, '30': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'src_proto': 'ss-ospf'}}, '40': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'src_proto': 'subshare'}}, '50': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'src_proto': 'ospf'}}, '60': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'src_proto': 'bgp'}}}}}
        self.rtmap_out_red={'red_out' :{'map_type': 'bgp-outbound', 'prio': {'10': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'src_proto': 'ss-bgp'}}, '20': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'src_proto': 'local'}}, '30': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'src_proto': 'ss-ospf'}}, '40': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'src_proto': 'subshare'}}, '50': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'src_proto': 'ospf'}}, '60': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'src_proto': 'bgp'}}}}}
        self.rtmap_out_default2={'default2_out' :{'map_type': 'bgp-outbound', 'prio': {'10': {'comment': '', 'enabled': 'true', 'set': {'action': 'deny'}, 'gms_marked': 'false', 'match': {'src_proto': 'ss-bgp'}}, '20': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'src_proto': 'local'}}, '30': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'src_proto': 'ss-ospf'}}, '40': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'src_proto': 'subshare'}}, '50': {'comment': '', 'enabled': 'true', 'set': {'action': 'deny'}, 'gms_marked': 'false', 'match': {'src_proto': 'ospf'}}, '60': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'src_proto': 'bgp'}}}}}
        self.bgp_config_default={'asn':'100','rtr_id':(lab_credentials.get('ip_1679'))}
        self.bgp_config_red={'asn':'300','rtr_id':(lab_credentials.get('ip_1680'))}
        self.bgp_config_default2={'asn':'300','rtr_id':(lab_credentials.get('ip_1680'))}
        self.bgp_config_default_neigh1={"remote_as": 200,'n_ip' : self.tb_params[self.bgp_default[3]], 'rtmap_outbound' : list(self.rtmap_out_default.keys())[0]}
        self.bgp_config_default2_neigh1={"remote_as": 400, 'n_ip' : self.tb_params[self.bgp_default2[3]],  'rtmap_outbound' : list(self.rtmap_out_default2.keys())[0]}
        self.bgp_config_red_neigh1={"remote_as": 400, 'n_ip' : self.tb_params[self.bgp_red[3]], 'rtmap_outbound' : list(self.rtmap_out_red.keys())[0]}
        self.bgp_config_default_vr=['router bgp 200', ' bgp log-neighbor-changes', 'redistribute connected', ' neighbor {} remote-as 100'.format(self.tb_params[self.bgp_default[2]]), 'exit', 'exit']
        self.bgp_config_red_vr=['router bgp 400', ' bgp log-neighbor-changes', 'redistribute connected', ' neighbor {} remote-as 300'.format(self.tb_params[self.bgp_red[2]]), 'exit', 'exit']
        self.bgp_config_default2_vr=['router bgp 400', ' bgp log-neighbor-changes', 'redistribute connected', ' neighbor {} remote-as 300'.format(self.tb_params[self.bgp_default2[2]]), 'exit', 'exit']
        f=self.drive_data['Bgp_default2_learned_nw_appliance']
        self.bgp_learned_route_default2_sp='.'.join(self.tb_params[f[0]].split('.')[0:-1])+'.0/'+f[1]


    def test_multivrf_routemap_outbound_subsharebgp_permit_deny(self):
        self.step.genStep('Clear old BGP configuration on VR')
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.clear_bgp(VR=self.vrs[self.vr_ix_r])
        self.clear_bgp(VR=self.vrs[self.vr_ix_d2])
        self.step.genStep('Clear old BGP configuration on appliance')
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_d],'Red')
        self.DisableBGP(self.sps[self.sp_ix_r])
        self.DisableBGP(self.sps[self.sp_ix_r],'Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'','Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'','Red')
        self.step.genStep('Clear old BGP outbound routemap on appliance')
        self.delete_BGPOutboundRouteMap(self.sp_ix_d)
        self.delete_BGPOutboundRouteMap(self.sp_ix_r)
        self.delete_BGPOutboundRouteMap(self.sp_ix_d2)
        self.step.genStep('Configure BGP outbound routemap on appliance')
        self.BGPCli.configBGPOutboundRouteMap(self.sp_ix_d,self.rtmap_out_default)
        self.BGPCli.configBGPOutboundRouteMap(self.sp_ix_r,self.rtmap_out_default2)
        self.step.genStep("Configure BGP outbound routemap to deny subshare BGP learned route on SP2 default vrf")
        self.BGPCli.configBGPOutboundRouteMap(self.sp_ix_r,self.rtmap_out_red)
        self.step.genStep('Configure BGP on VRF Red')
        self.configbgp(self.sps[self.sp_ix_r],'Red',**self.bgp_config_red)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_r],vrfname='Red',**self.bgp_config_red_neigh1)
        self.ConfigVR(self.bgp_config_red_vr,VR=self.vrs[self.vr_ix_r])
        self.show_vr_config(self.vrs[self.vr_ix_r])
        self.step.genStep('Validate BGP peering status on VRF Red')
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_red[3]],self.spsessions[self.sp_ix_r],'Red','Established',20))
        self.step.genStep('Configure BGP on VRF Default')
        self.configbgp(self.sps[self.sp_ix_d],**self.bgp_config_default)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_d],vrfname='Default',**self.bgp_config_default_neigh1)
        self.ConfigVR(self.bgp_config_default_vr,VR=self.vrs[self.vr_ix_d])
        self.show_vr_config(self.vrs[self.vr_ix_d])
        self.step.genStep('Validate BGP peering status on VRF Default')
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_default[3]],appliance=self.spsessions[self.sp_ix_d],retry=10))
        self.step.genStep('Configure BGP on VRF Default on SP2')
        self.configbgp(self.sps[self.sp_ix_d2],**self.bgp_config_default2)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_d2],vrfname='Default',**self.bgp_config_default2_neigh1)
        self.ConfigVR(self.bgp_config_default2_vr,VR=self.vrs[self.vr_ix_d2])
        self.show_vr_config(self.vrs[self.vr_ix_d2])
        self.step.genStep('Validate BGP peering status on VRF Default: SP2')
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_default2[3]],appliance=self.spsessions[self.sp_ix_d2],retry=20))
        self.step.genStep("Check Routes are properly learned and redistributed on VRF Red")
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Default',1,1))
        self.step.genStep("Check Routes are properly learned and redistributed on VRF Default")
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_sp,'Red',1,1))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default2_sp,'Red',3,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,'Red',3,1))
        self.step.genStep("Ensure subshare BGP learned routes are not redistributed  by SP2 to BGP peer(VR)")
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_sp,1,1))
        self.step.genStep("Check Routes on VR")
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.bgp_learned_route_default2_sp))
        #assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default2_vr))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_vr))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_vr))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_default_vr,1,1))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.bgp_learned_route_red_vr,1,1))
        #Update routemap
        self.step.genStep("Update outbound routemap to allow subshare BGP learned route to redistribute through BGP")
        self.rtmap_out_default2['default2_out']['prio']['10']['set']['action']='permit'
        self.BGPCli.configBGPOutboundRouteMap(self.sp_ix_d2,self.rtmap_out_default2)
        time.sleep(30)
        self.step.genStep("Check Routes are properly learned and redistributed on VRF Red")
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Default',1,1))
        self.step.genStep("Check Routes are properly learned and redistributed on VRF Default")
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_sp,'Red',1,1))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default2_sp,'Red',3,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,'Red',3,1))
        self.step.genStep("Ensure subshare BGP learned routes are redistributed by SP2 to BGP peer(VR)")
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_sp))
        self.step.genStep("Check Routes on VR")
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.bgp_learned_route_default2_sp))
        #assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default2_vr))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_vr))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_vr))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_default_vr,1,1))

    def after(self):
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.clear_bgp(VR=self.vrs[self.vr_ix_r])
        self.clear_bgp(VR=self.vrs[self.vr_ix_d2])
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_d],'Red')
        self.DisableBGP(self.sps[self.sp_ix_r])
        self.DisableBGP(self.sps[self.sp_ix_r],'Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'','Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'','Red')
        self.delete_BGPOutboundRouteMap(self.sp_ix_d)
        self.delete_BGPOutboundRouteMap(self.sp_ix_r)
        self.delete_BGPOutboundRouteMap(self.sp_ix_d2)

