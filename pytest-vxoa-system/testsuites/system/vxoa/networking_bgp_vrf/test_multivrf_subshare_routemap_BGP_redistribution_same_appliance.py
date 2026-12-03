import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_multivrf_subshare_routemap_BGP_redistribution_same_appliance,
    pytest.mark.bgp_vrf,
    pytest.mark.bgp_phase2
]
class test_multivrf_subshare_routemap_BGP_redistribution_same_appliance(SystemVxoaBGPvrf, TestCase):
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
        b=self.drive_data['Bgp_red_learned_nw_appliance']
        c=self.drive_data['Bgp_default_learned_nw_vr']
        d=self.drive_data['Bgp_red_learned_nw_vr']
        e=self.drive_data['Bgp_red_learned_subshnw_vr']
        f=self.drive_data['Bgp_default2_learned_nw_appliance']
        g=self.drive_data['Bgp_default_learned_subshnw_vr']
        self.bgp_learned_route_red_sp='.'.join(self.tb_params[b[0]].split('.')[0:-1])+'.0/'+b[1]
        self.bgp_learned_route_default_vr='.'.join(self.tb_params[c[0]].split('.')[0:-1])+'.0/'+c[1]
        self.bgp_learned_route_red_vr='.'.join(self.tb_params[d[0]].split('.')[0:-1])+'.0/'+d[1]
        self.bgp_learned_route_red_subsh_vr='.'.join(self.tb_params[e[0]].split('.')[0:-1])+'.0/'+e[1]
        self.bgp_learned_route_default2_sp='.'.join(self.tb_params[f[0]].split('.')[0:-1])+'.0/'+f[1]
        self.bgp_learned_route_default_subsh_vr='.'.join(self.tb_params[g[0]].split('.')[0:-1])+'.0/'+g[1]
        self.subshare_rtmap_default={"rtmap_to_subsh_vrf_default":{"self":"rtmap_to_subsh_vrf_default","map_type":"subshare-out","prio":{'65505': {'comment': '', 'set': {'action': 'permit'}, 'self': 65505, 'enabled': True, 'gms_marked': False, 'match': {'src_proto': 'local'}},'65525': {'comment': '', 'set': {'action': 'permit'}, 'self': 65525, 'enabled': True, 'gms_marked': False, 'match': {'src_proto': 'ospf'}},"10":{"self":10,"comment":"","enabled":'true',"gms_marked":'false',"match":{"src_proto":"bgp"},"set":{"action":"permit"}}}}}
        self.subshare_rtmap_red={"rtmap_to_subsh_vrf_red":{"self":"rtmap_to_subsh_vrf_red","map_type":"subshare-out","prio":{'65505': {'comment': '', 'set': {'action': 'permit'}, 'self': 65505, 'enabled': True, 'gms_marked': False, 'match': {'src_proto': 'local'}},'65525': {'comment': '', 'set': {'action': 'permit'}, 'self': 65525, 'enabled': True, 'gms_marked': False, 'match': {'src_proto': 'ospf'}},"20":{"self":20,"comment":"","enabled":'true',"gms_marked":'false',"match":{"src_proto":"bgp"},"set":{"action":"deny"}}}}}
        self.bgp_config_default2={'asn':'200','rtr_id':(lab_credentials.get('ip_1680'))}
        self.bgp_config_red={'asn':'300','rtr_id':(lab_credentials.get('ip_1680'))}
        self.bgp_config_default2_neigh1={"remote_as": 300, 'n_ip' : self.tb_params[self.bgp_default2[3]]}
        self.bgp_config_red_neigh1={"remote_as": 400, 'n_ip' : self.tb_params[self.bgp_red[3]]}
        self.bgp_config_default2_vr=['router bgp 300', ' bgp log-neighbor-changes', 'redistribute connected', ' neighbor {} remote-as 200'.format(self.tb_params[self.bgp_default2[2]]), 'exit', 'exit']
        self.bgp_config_red_vr=['router bgp 400', ' bgp log-neighbor-changes', 'redistribute connected', ' neighbor {} remote-as 300'.format(self.tb_params[self.bgp_red[2]]), 'exit', 'exit']


    def test_multivrf_subshare_routemap_BGP_redistribution_same_appliance(self):
        self.step.genStep('Configure subnet share routemap')
        self.ConfigureSubnetShareRoutemap(self.sp_ix_d2,self.subshare_rtmap_default)
        self.ConfigureSubnetShareRoutemap(self.sp_ix_r,self.subshare_rtmap_red)
        self.step.genStep('Assign subshare routemap on default and Red vrf')
        self.ConfigSubnetsharePerVRF(self.sps[self.sp_ix_d2],rtmap_to_subshare=list(self.subshare_rtmap_default.keys())[0])
        self.ConfigSubnetsharePerVRF(self.sps[self.sp_ix_r],'Red',rtmap_to_subshare=list(self.subshare_rtmap_red.keys())[0])
        self.step.genStep('Clear old BGP configuration on VR')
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
        self.step.genStep('Configure BGP on VRF Red')
        self.configbgp(self.sps[self.sp_ix_r],'Red',**self.bgp_config_red)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_r],vrfname='Red',**self.bgp_config_red_neigh1)
        self.ConfigVR(self.bgp_config_red_vr,VR=self.vrs[self.vr_ix_r])
        self.show_vr_config(self.vrs[self.vr_ix_r])
        self.step.genStep('Validate BGP peering status on VRF Red')
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_red[3]],self.spsessions[self.sp_ix_r],'Red','Established',20))
        self.step.genStep('Configure BGP on VRF Default')
        self.configbgp(self.sps[self.sp_ix_d2],**self.bgp_config_default2)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_d2],vrfname='Default',**self.bgp_config_default2_neigh1)
        self.ConfigVR(self.bgp_config_default2_vr,VR=self.vrs[self.vr_ix_d2])
        self.show_vr_config(self.vrs[self.vr_ix_d2])
        self.step.genStep('Validate BGP peering status on VRF Default')
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_default2[3]],appliance=self.spsessions[self.sp_ix_d2],retry=20))

        self.step.genStep('Verify appliance learns route from BGP peer and redistribute to remote SP in default VRF')
        self.step.genStep('BGP learned route on remote appliance on default vrf')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep('local route on remote appliance on default vrf')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_subsh_vr,**{'state': 'UP'}))
        self.step.genStep('Remote local route on BGP peer(VR) on default vrf')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default_vr,**{'state': 'UP'}))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_vr))
        self.step.genStep('local route redistribution to BGP peer:VR on default VR')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_subsh_vr))
        self.step.genStep('Verify Route redistribution on SDWAN fabric on red VRF. Policy set to deny')
        self.step.genStep('BGP learned route on remote appliance on VRF Red')
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Red',3,2))
        self.step.genStep('local route on remote appliance on Red VRF')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_vr,'Red',**{'state': 'UP'}))
        self.step.genStep('Remote local route on BGP peer(VR) on VRF Red')
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_subsh_vr,'Red',**{'state': 'UP'}))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_subsh_vr))
        self.step.genStep('local route redistribution to BGP peer:VR on Red VR')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_vr))
        self.step.genStep('Check BGP learned route on Red vrf is not redistributed to remote appliance on default vrf')
        assert_false(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_red_sp,'Default',3,2))
        self.step.genStep('local route of red vrf is not redistributed to remote appliance on default vrf')
        assert_false(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_red_vr,'Default',3,2))
        self.step.genStep('Check BGP learned route on default vrf is not redistributed to remote appliance on Red vrf')
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default2_sp,'Red',3,2))
        self.step.genStep('local route of default vrf is not redistributed to remote appliance on Red vrf')
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_vr,'Red',3,2))

        #Disable BGP in VRF segment Red
        self.step.genStep("Disable BGP in Red segment")
        self.bgp_config_red.update({'enable': 'false'})
        self.configbgp(self.sps[self.sp_ix_r],'Red',**self.bgp_config_red)
        time.sleep(45)
        assert_false(self.ValidateBGPStatus(self.tb_params[self.bgp_red[3]],self.spsessions[self.sp_ix_r],'Red','Established',4))
        self.step.genStep("Verify routed after disabling BGP in vrf Red")
        self.step.genStep('Verify appliance learns route from BGP peer and redistribute to remote SP in default VRF')
        self.step.genStep('BGP learned route on remote appliance on default vrf')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep('local route on remote appliance on default vrf')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_subsh_vr,**{'state': 'UP'}))
        self.step.genStep('Remote local route on BGP peer(VR) on default vrf')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default_vr,**{'state': 'UP'}))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_vr))
        self.step.genStep('local route redistribution to BGP peer:VR on default VR')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_subsh_vr))
        self.step.genStep('Verify Route redistribution on SDWAN fabric on red VRF. Policy set to deny')
        self.step.genStep('BGP learned route on remote appliance on VRF Red')
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',4,2))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Red',3,2))
        self.step.genStep('local route on remote appliance on Red VRF')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_vr,'Red',**{'state': 'UP'}))
        self.step.genStep('Remote local route on BGP peer(VR) on VRF Red')
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_subsh_vr,'Red',**{'state': 'UP'}))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_subsh_vr,3,2))
        #self.step.genStep('local route redistribution to BGP peer:VR on Red VR')
        #assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_vr))
        self.step.genStep('Check BGP learned route on default vrf is not redistributed to remote appliance on Red vrf')
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default2_sp,'Red',3,2))
        self.step.genStep('local route of default vrf is not redistributed to remote appliance on Red vrf')
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_vr,'Red',3,2))

        #Enable BGP in VRF segment Red
        self.step.genStep("Enable BGP in Red segment")
        self.bgp_config_red.update({'enable': 'true'})
        self.configbgp(self.sps[self.sp_ix_r],'Red',**self.bgp_config_red)
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_default2[3]],appliance=self.spsessions[self.sp_ix_d2],retry=20))
        self.step.genStep('Validate BGP peering status on VRF Red')
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_default2[3]],appliance=self.spsessions[self.sp_ix_d2],retry=20))
        self.step.genStep('Verify appliance learns route from BGP peer and redistribute to remote SP in default VRF')
        self.step.genStep('BGP learned route on remote appliance on default vrf')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep('local route on remote appliance on default vrf')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_subsh_vr,**{'state': 'UP'}))
        self.step.genStep('Remote local route on BGP peer(VR) on default vrf')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default_vr,**{'state': 'UP'}))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_vr))
        self.step.genStep('local route redistribution to BGP peer:VR on default VR')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_subsh_vr))
        self.step.genStep('Verify Route redistribution on SDWAN fabric on red VRF. Policy set to deny')
        self.step.genStep('BGP learned route on remote appliance on VRF Red')
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Red',3,2))
        self.step.genStep('local route on remote appliance on Red VRF')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_vr,'Red',**{'state': 'UP'}))
        self.step.genStep('Remote local route on BGP peer(VR) on VRF Red')
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_subsh_vr,'Red',**{'state': 'UP'}))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_subsh_vr))
        self.step.genStep('local route redistribution to BGP peer:VR on Red VR')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_vr))
        self.step.genStep('Check BGP learned route on Red vrf is not redistributed to remote appliance on default vrf')
        assert_false(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_red_sp,'Default',3,2))
        self.step.genStep('local route of red vrf is not redistributed to remote appliance on default vrf')
        assert_false(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_red_vr,'Default',3,2))
        self.step.genStep('Check BGP learned route on default vrf is not redistributed to remote appliance on Red vrf')
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default2_sp,'Red',3,2))
        self.step.genStep('local route of default vrf is not redistributed to remote appliance on Red vrf')
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_vr,'Red',3,2))

        #Disable BGP in VRF segment Default
        self.step.genStep("Disable BGP in Default segment")
        self.bgp_config_default2.update({'enable': 'false'})
        self.configbgp(self.sps[self.sp_ix_d2],**self.bgp_config_default2)
        time.sleep(45)
        assert_false(self.ValidateBGPStatus(self.tb_params[self.bgp_default2[3]],appliance=self.spsessions[self.sp_ix_d2],retry=4))
        self.step.genStep("Verify routed after disabling BGP in vrf Default")
        assert_false(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default2_sp,'Default',3,2))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default2_sp,'Default',3,2))

        #Enable BGP in VRF segment Default
        self.step.genStep("Enable BGP in Default segment")
        self.bgp_config_default2.update({'enable': 'true'})
        self.configbgp(self.sps[self.sp_ix_d2],**self.bgp_config_default2)
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_default2[3]],appliance=self.spsessions[self.sp_ix_d2],retry=20))
        self.step.genStep('Verify appliance learns route from BGP peer and redistribute to remote SP in default VRF')
        self.step.genStep('BGP learned route on remote appliance on default vrf')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep('local route on remote appliance on default vrf')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_subsh_vr,**{'state': 'UP'}))
        self.step.genStep('Remote local route on BGP peer(VR) on default vrf')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default_vr,**{'state': 'UP'}))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_vr))
        self.step.genStep('local route redistribution to BGP peer:VR on default VR')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_subsh_vr))
        self.step.genStep('Verify Route redistribution on SDWAN fabric on red VRF. Policy set to deny')
        self.step.genStep('BGP learned route on remote appliance on VRF Red')
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Red',3,2))
        self.step.genStep('local route on remote appliance on Red VRF')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_vr,'Red',**{'state': 'UP'}))
        self.step.genStep('Remote local route on BGP peer(VR) on VRF Red')
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_subsh_vr,'Red',**{'state': 'UP'}))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_subsh_vr))
        self.step.genStep('local route redistribution to BGP peer:VR on Red VR')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_vr))
        self.step.genStep('Check BGP learned route on Red vrf is not redistributed to remote appliance on default vrf')
        assert_false(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_red_sp,'Default',3,2))
        self.step.genStep('local route of red vrf is not redistributed to remote appliance on default vrf')
        assert_false(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_red_vr,'Default',3,2))
        self.step.genStep('Check BGP learned route on default vrf is not redistributed to remote appliance on Red vrf')
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default2_sp,'Red',3,2))
        self.step.genStep('local route of default vrf is not redistributed to remote appliance on Red vrf')
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_vr,'Red',3,2))


        #Update subshare route map
        self.step.genStep('Update default vrf subshare routemap to deny BGP redistribution')
        self.subshare_rtmap_default["rtmap_to_subsh_vrf_default"]["prio"]["10"]["set"]["action"]="deny"
        self.ConfigureSubnetShareRoutemap(self.sp_ix_d2,self.subshare_rtmap_default)
        self.step.genStep('Update Red vrf subshare routemap to allow BGP redistribution')
        self.subshare_rtmap_red["rtmap_to_subsh_vrf_red"]["prio"]["20"]["set"]["action"]="permit"
        self.ConfigureSubnetShareRoutemap(self.sp_ix_r,self.subshare_rtmap_red)
        time.sleep(30)
        self.step.genStep('Verify appliance learns route from BGP peer and redistribute to remote SP in default VRF: Policy set to Deny')
        self.step.genStep('BGP learned route on remote appliance on default vrf')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default2_sp,'Default',3,2))
        self.step.genStep('local route on remote appliance on default vrf')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_subsh_vr,**{'state': 'UP'}))
        self.step.genStep('Remote local route on BGP peer(VR) on default vrf')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default_vr,**{'state': 'UP'}))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_vr))
        self.step.genStep('local route redistribution to BGP peer:VR on default VR')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_subsh_vr))
        self.step.genStep('Verify Route redistribution on SDWAN fabric on red VRF. Policy set to allow')
        self.step.genStep('BGP learned route on remote appliance on VRF Red')
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Red'))
        self.step.genStep('local route on remote appliance on Red VRF')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_vr,'Red',**{'state': 'UP'}))
        self.step.genStep('Remote local route on BGP peer(VR) on VRF Red')
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_subsh_vr,'Red',**{'state': 'UP'}))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_subsh_vr))
        self.step.genStep('local route redistribution to BGP peer:VR on Red VR')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_vr))
        self.step.genStep('Check BGP learned route on Red vrf is not redistributed to remote appliance on default vrf')
        assert_false(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_red_sp,'Default',3,2))
        self.step.genStep('local route of red vrf is not redistributed to remote appliance on default vrf')
        assert_false(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_red_vr,'Default',3,2))
        self.step.genStep('Check BGP learned route on default vrf is not redistributed to remote appliance on Red vrf')
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default2_sp,'Red',3,2))
        self.step.genStep('local route of default vrf is not redistributed to remote appliance on Red vrf')
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_vr,'Red',3,2))

        #Disable BGP in VRF segment Default
        self.step.genStep("Disable BGP in Default segment")
        self.bgp_config_default2.update({'enable': 'false'})
        self.configbgp(self.sps[self.sp_ix_d2],**self.bgp_config_default2)
        time.sleep(45)
        assert_false(self.ValidateBGPStatus(self.tb_params[self.bgp_default2[3]],appliance=self.spsessions[self.sp_ix_d2],retry=4))
        self.step.genStep("Verify routed after disabling BGP in vrf Default")
        self.step.genStep('BGP learned route on remote appliance on VRF Red')
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Red'))


    def after(self):
        self.step.genStep('Clear BGP configuration')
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
        self.ConfigSubnetsharePerVRF(self.sps[self.sp_ix_d2])
        self.ConfigSubnetsharePerVRF(self.sps[self.sp_ix_r],'Red')
        #Delete configured route map

