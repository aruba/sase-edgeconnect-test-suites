import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_samevrf_ebgp_ASPathPropagate,
    pytest.mark.bgp_vrf,
    pytest.mark.bgp_phase1
]
class test_samevrf_ebgp_ASPathPropagate(SystemVxoaBGPvrf, TestCase):
    def init(self):
        self.bgp_default=self.drive_data['Bgp_default']
        self.bgp_default2=self.drive_data['Bgp_default2']
        self.sp_ix_d=int(self.bgp_default[0])
        self.sp_ix_d2=int(self.bgp_default2[0])
        self.vr_ix_d=int(self.bgp_default[1])
        self.vr_ix_d2=int(self.bgp_default2[1])
        self.bgp_config_default={'asn':'100','rtr_id':(lab_credentials.get('ip_1679'))}
        self.bgp_config_default2={'asn':'300','rtr_id':(lab_credentials.get('ip_1680')), 'remote_as_path_advertise': 'true'}
        self.bgp_config_default_neigh1={"remote_as": 200,'n_ip' : self.tb_params[self.bgp_default[3]]}
        self.bgp_config_default2_neigh1={"remote_as": 400, 'n_ip' : self.tb_params[self.bgp_default2[3]]}
        self.bgp_config_default_vr=['router bgp 200', ' bgp log-neighbor-changes', 'redistribute connected', ' neighbor {} remote-as 100'.format(self.tb_params[self.bgp_default[2]]), 'exit', 'exit']
        self.bgp_config_default2_vr=['router bgp 400', ' bgp log-neighbor-changes', 'redistribute connected', ' neighbor {} remote-as 300'.format(self.tb_params[self.bgp_default2[2]]), 'exit', 'exit']
        a=self.drive_data['Bgp_default_learned_nw_appliance']
        b=self.drive_data['Bgp_default2_learned_nw_appliance']
        self.bgp_learned_route_default_sp='.'.join(self.tb_params[a[0]].split('.')[0:-1])+'.0/'+a[1]
        self.bgp_learned_route_default2_sp='.'.join(self.tb_params[b[0]].split('.')[0:-1])+'.0/'+b[1]

    def test_samevrf_ebgp_ASPathPropagate(self):
        self.ConfigSubnetsharePerVRF(self.sps[self.sp_ix_d],add_local_asn='false')
        self.ConfigSubnetsharePerVRF(self.sps[self.sp_ix_d2],add_local_asn='false')
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.clear_bgp(VR=self.vrs[self.vr_ix_d2])
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_d],'Red')
        self.DisableBGP(self.sps[self.sp_ix_d2])
        self.DisableBGP(self.sps[self.sp_ix_d2],'Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'','Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d2],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d2],'','Red')
        self.configbgp(self.sps[self.sp_ix_d],**self.bgp_config_default)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_d],vrfname='Default',**self.bgp_config_default_neigh1)
        self.ConfigVR(self.bgp_config_default_vr,VR=self.vrs[self.vr_ix_d])
        self.show_vr_config(self.vrs[self.vr_ix_d])
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_default[3]],appliance=self.spsessions[self.sp_ix_d],retry=20))
        self.configbgp(self.sps[self.sp_ix_d2],**self.bgp_config_default2)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_d2],vrfname='Default',**self.bgp_config_default2_neigh1)
        self.ConfigVR(self.bgp_config_default2_vr,VR=self.vrs[self.vr_ix_d2])
        self.show_vr_config(self.vrs[self.vr_ix_d2])
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_default2[3]],appliance=self.spsessions[self.sp_ix_d2],retry=20))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default2_sp,'Red',3,1,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,'Red',3,1,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.bgp_learned_route_default2_sp))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_sp))
        self.step.genInfo('Validate AS path propagate')
        assert_equal(self.GetASPath(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_sp),str(self.bgp_config_default2['asn'])+' '+str(self.bgp_config_default_neigh1["remote_as"]))
        self.bgp_config_default2.update({'remote_as_path_advertise': 'false'})
        self.configbgp(self.sps[self.sp_ix_d2],**self.bgp_config_default2)
        time.sleep(30)
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default2_sp,'Red',3,1,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,'Red',3,1,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.bgp_learned_route_default2_sp))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_sp))
        self.step.genInfo('Validate AS path propagate after disabling')
        assert_equal(self.GetASPath(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_sp),str(self.bgp_config_default2['asn']))
        
    def after(self): 
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.clear_bgp(VR=self.vrs[self.vr_ix_d2])
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_d2])
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d2],'')
