import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_multivrf_AutoAdverdise_lan_wan,
    pytest.mark.bgp_vrf,
    pytest.mark.bgp_phase2,
    pytest.mark.bgp_cfd
]
class test_multivrf_AutoAdverdise_lan_wan(SystemVxoaBGPvrf, TestCase):
    '''
    Verified below defect fix
    VXOA-56022: Static Route Advertised via BGP even though Route is DOWN
    VXOA-56023: Local Route Advertised to BGP Peer when "Automatically advertise local LAN subnets" is Disabled
    VXOA-55883: Local wan side prefix started being advertised into BGP when 'add-local-wan disable' is configured

    Steps followed in the script:
        #Configure eBGP on default VRF between SP2 and VR
        #Configure eBGP on Red VRF between SP2 and VR
        #Configure Static route with nexthop on both vrf
        #Validate route advertisement on both vrf
        #Bring down static route nexthop on both VRF
        #Ensure static route status become DOWN and appliance stopped advertising this route over BGP
        #Bring UP static route and validate route advertisement
        #Disable Automatically adverdise local lan on both VRF and validate route advertisement
        #Enable Automatically adverdise local lan
        #Disable Automatically adverdise local wan on both VRF and validate route advertisement
        #Clear configuration
    author: vnatarajan
    '''
    def init(self):
        self.bgp_default=self.drive_data['Bgp_default']
        self.bgp_default2=self.drive_data['Bgp_default2']
        self.bgp_red=self.drive_data['Bgp_red']
        self.bgp_red2=self.drive_data['Bgp_red2']
        self.sp_ix_d=int(self.bgp_default[0])
        self.sp_ix_r=int(self.bgp_red[0])
        self.vr_ix_d=int(self.bgp_default[1])
        self.vr_ix_r=int(self.bgp_red[1])
        self.vr_ix_r2=int(self.bgp_red2[1])
        self.sp_ix_d2=int(self.bgp_default2[0])
        self.vr_ix_d2=int(self.bgp_default2[1])
        a=self.drive_data['Bgp_default_learned_nw_appliance']
        b=self.drive_data['Bgp_red_learned_nw_appliance']
        c=self.drive_data['Bgp_default_learned_nw_vr']
        d=self.drive_data['Bgp_red_learned_nw_vr']
        e=self.drive_data['Bgp_red_learned_subshnw_vr']
        f=self.drive_data['Bgp_default2_learned_nw_appliance']
        g=self.drive_data['Bgp_default_learned_subshnw_vr']
        h=self.drive_data['Bgp_default2_locallan']
        i=self.drive_data['Bgp_default2_localwan']
        j=self.drive_data['Bgp_red_locallan']
        self.bgp_learned_route_default_sp='.'.join(self.tb_params[a[0]].split('.')[0:-1])+'.0/'+a[1]
        self.bgp_learned_route_red_sp='.'.join(self.tb_params[b[0]].split('.')[0:-1])+'.0/'+b[1]
        self.bgp_learned_route_default_vr='.'.join(self.tb_params[c[0]].split('.')[0:-1])+'.0/'+c[1]
        self.bgp_learned_route_red_vr='.'.join(self.tb_params[d[0]].split('.')[0:-1])+'.0/'+d[1]
        self.bgp_learned_route_red_subsh_vr='.'.join(self.tb_params[e[0]].split('.')[0:-1])+'.0/'+e[1]
        self.bgp_learned_route_default2_sp='.'.join(self.tb_params[f[0]].split('.')[0:-1])+'.0/'+f[1]
        self.bgp_learned_route_default_subsh_vr='.'.join(self.tb_params[g[0]].split('.')[0:-1])+'.0/'+g[1]
        self.default2_local_lan='.'.join(self.tb_params[h[0]].split('.')[0:-1])+'.0/'+h[1]
        self.default2_local_wan='.'.join(self.tb_params[i[0]].split('.')[0:-1])+'.0/'+i[1]
        self.red_local_lan='.'.join(self.tb_params[j[0]].split('.')[0:-1])+'.0/'+j[1]
        self.bgp_config_default2={'asn':'200','rtr_id':(lab_credentials.get('ip_1680'))}
        self.bgp_config_red={'asn':'300','rtr_id':(lab_credentials.get('ip_1680'))}
        self.bgp_config_default2_neigh1={"remote_as": 300, 'n_ip' : self.tb_params[self.bgp_default2[3]]}
        self.bgp_config_red_neigh1={"remote_as": 400, 'n_ip' : self.tb_params[self.bgp_red[3]]}
        self.bgp_config_default2_vr=['router bgp 300', ' bgp log-neighbor-changes', 'redistribute connected', ' neighbor {} remote-as 200'.format(self.tb_params[self.bgp_default2[2]]), 'exit', 'exit']
        self.bgp_config_red_vr=['router bgp 400', ' bgp log-neighbor-changes', 'redistribute connected', ' neighbor {} remote-as 300'.format(self.tb_params[self.bgp_red[2]]), 'exit', 'exit']
        k=self.drive_data['ecvb_lan0_tg']
        l=self.drive_data['ecvb_lan2_vr']
        self.static_route_default=[(lab_credentials.get('ip_0266') + '/24'), self.tb_params[k[1]]]
        self.static_route_red=[(lab_credentials.get('ip_0220') + '/24'), self.tb_params[l[1]]]
        self.vr_interface_down=['interface {}'.format(l[0]), 'shutdown', 'exit', 'exit']
        self.vr_interface_up=['interface {}'.format(l[0]), 'no shutdown', 'exit', 'exit']
        self.tg_interface_down='ifdown {}'.format(k[0])
        self.tg_interface_up='ifup {}'.format(k[0])

    def test_multivrf_AutoAdverdise_lan_wan(self):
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
        self.step.genStep('Create static route on appliance on both vrf')
        self.create_static_route(self.sps[self.sp_ix_r],'Red',subnet=self.static_route_red[0],nhop=self.static_route_red[1])
        self.create_static_route(self.sps[self.sp_ix_d2],'Default',subnet=self.static_route_default[0],nhop=self.static_route_default[1])
        time.sleep(30)
        self.step.genStep('Verify static route status on appliance')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.static_route_default[0],**{'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.static_route_red[0],'Red',**{'state': 'UP'}))
        self.step.genStep('Verify static route is redistributed to VR on Default VR')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.static_route_default[0]))
        self.step.genStep('Verify static route is redistributed to VR on Red VR')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.static_route_red[0]))
        self.step.genStep('Bring down static route next hop on both vrf')
        self.ConfigVR(self.vr_interface_down,VR=self.vrs[self.vr_ix_r2])
        self.tgs[0]['tgsess'].execute(self.tg_interface_down)
        logging.info("Wait for 40 sec")
        time.sleep(60)
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.static_route_default[0],**{'state': 'DOWN'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.static_route_red[0],'Red',**{'state': 'DOWN'}))
        self.step.genStep('Verify static route is not redistributed to VR on Default VR')
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.static_route_default[0],1,1))
        self.step.genStep('Verify static route is not redistributed to VR on Red VR')
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.static_route_red[0],1,1))
        self.step.genStep('Verify static route is not subshared')
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.static_route_default[0],'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.static_route_red[0],'Red',1,1))
        self.step.genStep("Verify other route's redistribution are not affected due to static route next hop down")
        self.step.genStep('Route learning validation on vrf Default')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_vr))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.default2_local_wan))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.default2_local_lan))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_subsh_vr))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default2_sp,'Red',1,1))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.default2_local_lan,'Default'))
        self.step.genStep('Route learning validation on vrf Red')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_vr))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.red_local_lan))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_subsh_vr))
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_red_sp,'Default',1,1))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.red_local_lan,'Red'))
        self.step.genStep('Bring UP static route next hop on both vrf')
        self.ConfigVR(self.vr_interface_up,VR=self.vrs[self.vr_ix_r2])
        self.tgs[0]['tgsess'].execute(self.tg_interface_up)
        self.step.genStep('Verify static route status on appliance')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.static_route_default[0],**{'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.static_route_red[0],'Red',**{'state': 'UP'}))
        self.step.genStep('Disable Automatically adverdise local lan subnet on both vrf')
        self.ConfigSubnetsharePerVRF(self.sps[self.sp_ix_d2],add_local_lan='false')
        self.ConfigSubnetsharePerVRF(self.sps[self.sp_ix_r],'Red',add_local_lan='false')
        time.sleep(60)
        self.step.genStep('Verify local lan routes are not adverdised to VR on default vrf')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_vr))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.default2_local_wan))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.default2_local_lan,1,1))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_subsh_vr))
        self.step.genStep('Route learning validation on appliance: vrf Default')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default2_sp,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.default2_local_lan,'Default',1,1))
        self.step.genStep('Verify local lan routes are not adverdised to VR on Red vrf')
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_vr))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.red_local_lan,1,1))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_subsh_vr))
        self.step.genStep('Route learning validation on appliance: vrf Red')
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_red_sp,'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.red_local_lan,'Red',1,1))
        self.step.genStep('Verify static route is redistributed to VR on Default VR')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.static_route_default[0]))
        self.step.genStep('Verify static route is redistributed to VR on Red VR')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.static_route_red[0]))
        self.step.genStep('Disable Automatically adverdise local wan subnet on both vrf and enable Automatically adverdise local lan subnet on both vrf')
        self.ConfigSubnetsharePerVRF(self.sps[self.sp_ix_d2],add_local_wan='false')
        self.ConfigSubnetsharePerVRF(self.sps[self.sp_ix_r],'Red',add_local_wan='false')
        time.sleep(60)
        self.step.genStep('Verify local wan routes are not adverdised to VR on default vrf')
        # Commenting out below verifications on Confirming behaviour with Mahendra
        #assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],
        # self.bgp_learned_route_default_vr))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.default2_local_lan))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.default2_local_wan,1,1))
        #assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],
        # self.bgp_learned_route_default_vr))
        self.step.genStep('Route learning validation on appliance: vrf Default')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_default2_sp,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.default2_local_wan,'Default',1,1))
        self.step.genStep('Route learning validation on vrf Red')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_vr))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.red_local_lan))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_subsh_vr))
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.red_local_lan,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_red_sp,'Default',1,1))
        self.step.genStep('Verify static route is redistributed to VR on Default VR')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.static_route_default[0]))
        self.step.genStep('Verify static route is redistributed to VR on Red VR')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.static_route_red[0]))

    def after(self):
        self.ConfigVR(self.vr_interface_up,VR=self.vrs[self.vr_ix_r2])
        self.tgs[0]['tgsess'].execute(self.tg_interface_up)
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
        self.delete_static_routes(self.sps[self.sp_ix_r])
        self.delete_static_routes(self.sps[self.sp_ix_d2])
        self.delete_static_routes(self.sps[self.sp_ix_r], 'Red')
        self.delete_static_routes(self.sps[self.sp_ix_d2], 'Red')