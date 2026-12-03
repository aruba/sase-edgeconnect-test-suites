import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_multivrf_SameSubnetonBothVrf,
    pytest.mark.bgp_vrf,
    pytest.mark.bgp_phase2,
    pytest.mark.bgp_cfd
]
class test_multivrf_SameSubnetonBothVrf(SystemVxoaBGPvrf, TestCase):
    '''
    This testcases validate the fix VXOA-55127 and #behaviour when same subnet is learned on different VRF
    Steps:
        #Configure eBGP session between SP1 and VR1 on Default VRF
        #Configure eBGP session between SP2 and VR5 on Red vrf
        #Add same static route on both VR
        #Validate route learning and redistribution by appliance and VR
        #Ensure no community added to routes redistributed by appliance
    author: vnatarajan
    '''
    def init(self):
        self.bgp_default=self.drive_data['Bgp_default']
        self.bgp_red=self.drive_data['Bgp_red']
        self.sp_ix_d=int(self.bgp_default[0])
        self.sp_ix_r=int(self.bgp_red[0])
        self.vr_ix_d=int(self.bgp_default[1])
        self.vr_ix_r=int(self.bgp_red[1])
        self.bgp_config_default={'asn':'100','rtr_id':(lab_credentials.get('ip_1679'))}
        self.bgp_config_red={'asn':'300','rtr_id':(lab_credentials.get('ip_1680'))}
        self.bgp_config_default_neigh1={"remote_as": 200,'n_ip' : self.tb_params[self.bgp_default[3]]}
        self.bgp_config_red_neigh1={"remote_as": 400, 'n_ip' : self.tb_params[self.bgp_red[3]]}
        self.bgp_config_default_vr=['router bgp 200', ' bgp log-neighbor-changes', 'redistribute connected', 'redistribute static', ' neighbor {} remote-as 100'.format(self.tb_params[self.bgp_default[2]]), 'exit', 'exit']
        self.bgp_config_red_vr=['router bgp 400', ' bgp log-neighbor-changes', 'redistribute connected', 'redistribute static', 'neighbor {} remote-as 300'.format(self.tb_params[self.bgp_red[2]]), 'exit', 'exit']
        a=self.drive_data['Bgp_default_learned_nw_appliance']
        b=self.drive_data['Bgp_red_learned_nw_appliance']
        c=self.drive_data['Bgp_default_learned_nw_vr']
        d=self.drive_data['Bgp_red_learned_nw_vr']
        self.bgp_learned_route_default_sp='.'.join(self.tb_params[a[0]].split('.')[0:-1])+'.0/'+a[1]
        self.bgp_learned_route_red_sp='.'.join(self.tb_params[b[0]].split('.')[0:-1])+'.0/'+b[1]
        self.bgp_learned_route_default_vr='.'.join(self.tb_params[c[0]].split('.')[0:-1])+'.0/'+c[1]
        self.bgp_learned_route_red_vr='.'.join(self.tb_params[d[0]].split('.')[0:-1])+'.0/'+d[1]
        self.static_route_default_nxthop=self.tb_params[self.drive_data['Bgp_default_tg'][0]]
        self.static_route_red_nxthop=self.tb_params[self.drive_data['Bgp_red_tg'][0]]
        self.static_route_default=[('ip route ' + lab_credentials.get('ip_0220') + ' 255.255.255.0 {}').format(self.static_route_default_nxthop), 'exit']
        self.static_route_red=[('ip route ' + lab_credentials.get('ip_0220') + ' 255.255.255.0 {}').format(self.static_route_red_nxthop), 'exit']
        self.unconfig_static_route=[('no ip route ' + lab_credentials.get('ip_0220') + ' 255.255.255.0'), 'exit']


    def test_multivrf_SameSubnetonBothVrf(self):
        self.step.genStep("Clear BGP configuration on VR")
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.clear_bgp(VR=self.vrs[self.vr_ix_r])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_d],'Red')
        self.DisableBGP(self.sps[self.sp_ix_r])
        self.DisableBGP(self.sps[self.sp_ix_r],'Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'','Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'','Red')
        self.step.genStep("Configure same static route on default and red segment BGP peer(VR)")
        self.ConfigVR(self.static_route_default,VR=self.vrs[self.vr_ix_d])
        self.ConfigVR(self.static_route_red,VR=self.vrs[self.vr_ix_r])
        self.step.genStep("Configure BGP on Appliance")
        self.configbgp(self.sps[self.sp_ix_r],'Red',**self.bgp_config_red)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_r],vrfname='Red',**self.bgp_config_red_neigh1)
        self.step.genStep("Configure BGP on VR")
        self.ConfigVR(self.bgp_config_red_vr,VR=self.vrs[self.vr_ix_r])
        self.show_vr_config(self.vrs[self.vr_ix_r])
        self.step.genStep("Validate BGP status")
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_red[3]],self.spsessions[self.sp_ix_r],'Red','Established',20))
        self.step.genStep("Configure BGP on Appliance")
        self.configbgp(self.sps[self.sp_ix_d],**self.bgp_config_default)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_d],vrfname='Default',**self.bgp_config_default_neigh1)
        self.step.genStep("Configure BGP on VR")
        self.ConfigVR(self.bgp_config_default_vr,VR=self.vrs[self.vr_ix_d])
        self.show_vr_config(self.vrs[self.vr_ix_d])
        self.step.genStep("Validate BGP status")
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_default[3]],appliance=self.spsessions[self.sp_ix_d],retry=10))
        self.step.genStep("Verify both vrf has same subnet with different route and subnet shares properly")
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],(lab_credentials.get('ip_0220') + '/24'),**{'learned_bgp': 'True', 'state': 'UP', 'aspath' : '200'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],(lab_credentials.get('ip_0220') + '/24'),**{'learned_bgp': 'True', 'state': 'UP', 'aspath' : '100,200'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],(lab_credentials.get('ip_0220') + '/24'),'Red',**{'learned_bgp': 'True', 'state': 'UP', 'aspath' : '400'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],(lab_credentials.get('ip_0220') + '/24'),'Red',**{'learned_bgp': 'True', 'state': 'UP', 'aspath' : '300,400'}))
        #If community is not added to the routes, then the output of the command 'show ip bgp community' will be ''
        for vr in [self.vrs[self.vr_ix_d], self.vrs[self.vr_ix_r]]:
            o=vr['vr_sess'].execute('show ip bgp community')
            logging.info('Command "show ip bgp community" output:{}'.format(o))
            assert_true(o=='','Appliance is adding community to the routes redistributed through BGP or some BGP issue')
        self.step.genStep("Validate route learning and redistribution in appliance")
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Default',1,1))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_default_sp,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default_sp,'Red',1,1))
        self.step.genStep("Validate route learning in VR")
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.bgp_learned_route_default_vr))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_vr))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_default_vr,1,1))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.bgp_learned_route_red_vr,1,1))

    def after(self):
        self.step.genStep("Clear configuration")
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.clear_bgp(VR=self.vrs[self.vr_ix_r])
        self.ConfigVR(self.unconfig_static_route,VR=self.vrs[self.vr_ix_d])
        self.ConfigVR(self.unconfig_static_route,VR=self.vrs[self.vr_ix_r])
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_d],'Red')
        self.DisableBGP(self.sps[self.sp_ix_r])
        self.DisableBGP(self.sps[self.sp_ix_r],'Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'','Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'','Red')
