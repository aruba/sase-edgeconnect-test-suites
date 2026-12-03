import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_multivrf_routemap_inbound_community_permit_deny,
    pytest.mark.bgp_vrf,
    pytest.mark.bgp_phase1
]
class test_multivrf_routemap_inbound_community_permit_deny(SystemVxoaBGPvrf, TestCase):
    def init(self):
        self.bgp_default=self.drive_data['Bgp_default']
        self.bgp_red=self.drive_data['Bgp_red']
        self.sp_ix_d=int(self.bgp_default[0])
        self.sp_ix_r=int(self.bgp_red[0])
        self.vr_ix_d=int(self.bgp_default[1])
        self.vr_ix_r=int(self.bgp_red[1])
        a=self.drive_data['Bgp_default_learned_nw_appliance']
        b=self.drive_data['Bgp_red_learned_nw_appliance']
        c=self.drive_data['Bgp_default_learned_nw_vr']
        d=self.drive_data['Bgp_red_learned_nw_vr']
        self.bgp_learned_route_default_sp='.'.join(self.tb_params[a[0]].split('.')[0:-1])+'.0/'+a[1]
        self.bgp_learned_route_red_sp='.'.join(self.tb_params[b[0]].split('.')[0:-1])+'.0/'+b[1]
        self.bgp_learned_route_default_vr='.'.join(self.tb_params[c[0]].split('.')[0:-1])+'.0/'+c[1]
        self.bgp_learned_route_red_vr='.'.join(self.tb_params[d[0]].split('.')[0:-1])+'.0/'+d[1]
        self.rtmap_default_in = {'default_in' : {'map_type': 'bgp-inbound', 'prio': {'20': {'enabled': 'true', 'set': {'action': 'deny'}, 'gms_marked': 'false', 'match': {'prefix': '', 'comm_flt': '200:800', 'src_proto': 'bgp'}}}}}
        self.rtmap_red_in = {'red_in' : {'map_type': 'bgp-inbound', 'prio': {'10': {'enabled': 'true', 'set': {'action': 'permit'}, 'gms_marked': 'false', 'match': {'prefix': '', 'comm_flt': '400:500', 'src_proto': 'bgp'}}}}}
        self.bgp_config_default={'asn':'100','rtr_id':(lab_credentials.get('ip_1679'))}
        self.bgp_config_red={'asn':'300','rtr_id':(lab_credentials.get('ip_1680')), 'remote_as_path_advertise':'false'}

        self.bgp_config_default_neigh1={"remote_as": 200,'n_ip' : self.tb_params[self.bgp_default[3]], 'rtmap_inbound' : list(self.rtmap_default_in.keys())[0]}
        self.bgp_config_red_neigh1={"remote_as": 400, 'n_ip' : self.tb_params[self.bgp_red[3]], 'rtmap_inbound' : list(self.rtmap_red_in.keys())[0]}
        e=self.tb_params[self.bgp_default[2]]
        f=self.tb_params[self.bgp_red[2]]
        self.bgp_config_default_vr=['router bgp 200', ' bgp log-neighbor-changes', 'redistribute connected', ' neighbor {} remote-as 100'.format(e),'neighbor {} route-map p1 out'.format(e), 'neighbor {} send-community'.format(e),'exit', 'exit']
        self.route_map_default_vr=['route-map p1 permit 10', 'match route-type local', 'set community 200:800', 'exit']
        self.bgp_config_red_vr=['router bgp 400', ' bgp log-neighbor-changes', 'redistribute connected', ' neighbor {} remote-as 300'.format(f),'neighbor {} route-map p1 out'.format(f), 'neighbor {} send-community'.format(f), 'exit', 'exit']
        self.route_map_red_vr=['route-map p1 permit 10', 'match route-type local', 'set community 400:500', 'exit']
        self.clear_route_map=['no route-map p1']

    def test_multivrf_routemap_inbound_community_permit_deny(self):
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.clear_bgp(VR=self.vrs[self.vr_ix_r])
        self.ConfigVR(self.clear_route_map,self.vrs[self.vr_ix_d])
        self.ConfigVR(self.clear_route_map,self.vrs[self.vr_ix_r])
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_d],'Red')
        self.DisableBGP(self.sps[self.sp_ix_r])
        self.DisableBGP(self.sps[self.sp_ix_r],'Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'','Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'','Red')
        self.delete_BGPInboundRouteMap(self.sp_ix_d)
        self.delete_BGPInboundRouteMap(self.sp_ix_r)
        self.BGPCli.configBGPInboundRouteMap(self.sp_ix_d,self.rtmap_default_in)
        self.BGPCli.configBGPInboundRouteMap(self.sp_ix_r,self.rtmap_red_in)
        self.configbgp(self.sps[self.sp_ix_r],'Red',**self.bgp_config_red)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_r],vrfname='Red',**self.bgp_config_red_neigh1)
        self.ConfigVR(self.route_map_red_vr,VR=self.vrs[self.vr_ix_r])
        self.ConfigVR(self.bgp_config_red_vr,VR=self.vrs[self.vr_ix_r])
        self.show_vr_config(self.vrs[self.vr_ix_r])
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_red[3]],self.spsessions[self.sp_ix_r],'Red','Established',20))
        self.configbgp(self.sps[self.sp_ix_d],**self.bgp_config_default)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_d],vrfname='Default',**self.bgp_config_default_neigh1)
        self.ConfigVR(self.route_map_default_vr,VR=self.vrs[self.vr_ix_d])
        self.ConfigVR(self.bgp_config_default_vr,VR=self.vrs[self.vr_ix_d])
        self.show_vr_config(self.vrs[self.vr_ix_d])
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_default[3]],appliance=self.spsessions[self.sp_ix_d],retry=10))
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP',"community":"400:500"}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP',"community":"400:500"}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Default',1,1,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Default',1,1,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,'Default',3,3,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_sp,'Default',3,3,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,'Red',1,1,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_sp,'Red',1,1,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.bgp_learned_route_default_vr))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_vr))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_default_vr,1,1))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.bgp_learned_route_red_vr,1,1))

    def after(self):
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.clear_bgp(VR=self.vrs[self.vr_ix_r])
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_d],'Red')
        self.DisableBGP(self.sps[self.sp_ix_r])
        self.DisableBGP(self.sps[self.sp_ix_r],'Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'','Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'','Red')
        self.delete_BGPInboundRouteMap(self.sp_ix_d)
        self.delete_BGPInboundRouteMap(self.sp_ix_r)
        self.delete_BGPInboundRouteMap(self.sp_ix_d)
        self.delete_BGPInboundRouteMap(self.sp_ix_r)
