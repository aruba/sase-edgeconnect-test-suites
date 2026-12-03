import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_multivrf_routemap_outbound_BGP,
    pytest.mark.bgp_vrf,
    pytest.mark.bgp_phase1
]
class test_multivrf_routemap_outbound_BGP(SystemVxoaBGPvrf, TestCase):
    def init(self):
        self.bgp_default=self.drive_data['Bgp_default']
        self.bgp_red=self.drive_data['Bgp_red']
        self.bgp_red2=self.drive_data['Bgp_red2']
        self.sp_ix_d=int(self.bgp_default[0])
        self.sp_ix_r=int(self.bgp_red[0])
        self.sp_ix_r2=int(self.bgp_red2[0])
        self.vr_ix_d=int(self.bgp_default[1])
        self.vr_ix_r=int(self.bgp_red[1])
        self.vr_ix_r2=int(self.bgp_red2[1])
        self.rtmap_out_default={'default_out' :{'map_type': 'bgp-outbound', 'prio': {'10': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'src_proto': 'ss-bgp'}}, '20': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'prefix': '', 'src_proto': 'local'}}, '30': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'src_proto': 'ss-ospf'}}, '40': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'src_proto': 'subshare', 'prefix': ''}}, '50': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'src_proto': 'ospf'}}, '60': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'src_proto': 'bgp'}}}}}
        self.rtmap_out_red={'red_out' :{'map_type': 'bgp-outbound', 'prio': {'10': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'src_proto': 'ss-bgp'}}, '20': {'comment': '', 'enabled': 'true', 'set': {'bgp_med': '80','action': 'permit'}, 'gms_marked': 'false', 'match': {'prefix': '', 'src_proto': 'local'}}, '30': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'src_proto': 'ss-ospf'}}, '40': {'comment': '', 'enabled': 'true', 'set': {'action': 'deny'}, 'gms_marked': 'false', 'match': {'prefix' :'','src_proto': 'subshare'}}, '50': {'comment': '', 'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'src_proto': 'ospf'}}, '60': {'comment': '', 'enabled': 'true', 'set': {'action': 'deny'}, 'gms_marked': 'false', 'match': {'src_proto': 'bgp'}}}}}
        self.bgp_config_default={'asn':'600','rtr_id':(lab_credentials.get('ip_1679'))}
        self.bgp_config_red={'asn':'100','rtr_id':(lab_credentials.get('ip_0013'))}
        self.bgp_config_default_neigh1={"remote_as": 700,'n_ip' : self.tb_params[self.bgp_default[3]], 'rtmap_outbound' : list(self.rtmap_out_default.keys())[0]}
        self.bgp_config_red_neigh1={"remote_as": 200,'n_ip' : self.tb_params[self.bgp_red[3]],'rtmap_outbound':list(self.rtmap_out_red.keys())[0]}
        self.bgp_config_red2_neigh1={"remote_as": 400, 'n_ip' : self.tb_params[self.bgp_red2[3]]}
        self.bgp_config_default_vr=['router bgp 700', ' bgp log-neighbor-changes', 'redistribute connected', ' neighbor {} remote-as 600'.format(self.tb_params[self.bgp_default[2]]), 'exit', 'exit']
        self.bgp_config_red_vr=['router bgp 200', ' bgp log-neighbor-changes', 'redistribute connected', ' neighbor {} remote-as 100'.format(self.tb_params[self.bgp_red[2]]), 'exit', 'exit']
        self.bgp_config_red2_vr=['router bgp 400', ' bgp log-neighbor-changes', 'redistribute connected', ' neighbor {} remote-as 100'.format(self.tb_params[self.bgp_red2[2]]), 'exit', 'exit']
        a=self.drive_data['Bgp_red_learned_nw_appliance']
        b=self.drive_data['Bgp_red2_learned_nw_appliance']
        c=self.drive_data['Bgp_default_learned_nw_appliance']
        d=self.drive_data['Bgp_default_learned_nw_vr']
        self.bgp_learned_route_default_sp='.'.join(self.tb_params[c[0]].split('.')[0:-1])+'.0/'+c[1]
        self.bgp_learned_route_red_sp='.'.join(self.tb_params[a[0]].split('.')[0:-1])+'.0/'+a[1]
        self.bgp_learned_route_red2_sp='.'.join(self.tb_params[b[0]].split('.')[0:-1])+'.0/'+b[1]
        self.bgp_learned_route_default_vr='.'.join(self.tb_params[d[0]].split('.')[0:-1])+'.0/'+d[1]

    def test_multivrf_routemap_outbound_BGP(self):
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.clear_bgp(VR=self.vrs[self.vr_ix_r])
        self.clear_bgp(VR=self.vrs[self.vr_ix_r2])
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
        self.BGPCli.configBGPOutboundRouteMap(self.sp_ix_d,self.rtmap_out_default)
        self.BGPCli.configBGPOutboundRouteMap(self.sp_ix_r,self.rtmap_out_red)
        self.configbgp(self.sps[self.sp_ix_d],**self.bgp_config_default)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_d],vrfname='Default',**self.bgp_config_default_neigh1)
        self.ConfigVR(self.bgp_config_default_vr,VR=self.vrs[self.vr_ix_d])
        self.show_vr_config(self.vrs[self.vr_ix_d])
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_default[3]],appliance=self.spsessions[self.sp_ix_d],retry=10))
        self.configbgp(self.sps[self.sp_ix_r],'Red',**self.bgp_config_red)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_r],vrfname='Red',**self.bgp_config_red_neigh1)
        self.ConfigVR(self.bgp_config_red_vr,VR=self.vrs[self.vr_ix_r])
        self.show_vr_config(self.vrs[self.vr_ix_r])
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_red[3]],appliance=self.spsessions[self.sp_ix_r],vrf_name='Red',retry=20))
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_r2],vrfname='Red',**self.bgp_config_red2_neigh1)
        self.ConfigVR(self.bgp_config_red2_vr,VR=self.vrs[self.vr_ix_r2])
        self.show_vr_config(self.vrs[self.vr_ix_r2])
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_red2[3]],appliance=self.spsessions[self.sp_ix_r2],vrf_name='Red',retry=20))
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_r2],self.bgp_learned_route_red2_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red2_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_sp,'Red',1,1,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red2_sp,2,4))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r2],self.bgp_learned_route_red_sp))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.bgp_learned_route_default_vr))

    def after(self):
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.clear_bgp(VR=self.vrs[self.vr_ix_r])
        self.clear_bgp(VR=self.vrs[self.vr_ix_r2])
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
