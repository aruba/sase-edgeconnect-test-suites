import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_AutoAdverdise_lan_wan,
    pytest.mark.bgp_cfd_nonvrf
]
class test_AutoAdverdise_lan_wan(SystemVxoaBGPCFD, TestCase):
    '''
    Verified below defect fix
    VXOA-56022: Static Route Advertised via BGP even though Route is DOWN 
    VXOA-56023: Local Route Advertised to BGP Peer when "Automatically advertise local LAN subnets" is Disabled
    VXOA-55883: Local wan side prefix started being advertised into BGP when 'add-local-wan disable' is configured

    Steps followed in the script:
        #Configure eBGP between SP2 and VR
        #Configure Static route with nexthop 
        #Validate route advertisement
        #Bring down static route nexthop
        #Ensure static route status become DOWN and appliance stopped advertising this route over BGP
        #Bring UP static route and validate route advertisement
        #Disable Automatically adverdise local lan and validate route advertisement 
        #Enable Automatically adverdise local lan
        #Disable Automatically adverdise local wan and validate route advertisement 
        #Clear configuration
    author: vnatarajan
    '''
    def init(self):
        self.tg_names=self.drive_data['tg_TE_738']
        self.bgp_default=self.drive_data['Bgp_default']
        self.bgp_default2=self.drive_data['Bgp_default2']
        self.sp_ix_d=int(self.bgp_default[0])
        self.vr_ix_d=int(self.bgp_default[1])
        self.sp_ix_d2=int(self.bgp_default2[0])
        self.vr_ix_d2=int(self.bgp_default2[1])
        a=self.drive_data['Bgp_default_learned_nw_appliance']
        c=self.drive_data['Bgp_default_learned_nw_vr']
        f=self.drive_data['Bgp_default2_learned_nw_appliance']
        g=self.drive_data['Bgp_default_learned_subshnw_vr']
        h=self.drive_data['Bgp_default2_locallan']
        i=self.drive_data['Bgp_default2_localwan']
        self.bgp_learned_route_default_sp='.'.join(self.tb_params[a[0]].split('.')[0:-1])+'.0/'+a[1]
        self.bgp_learned_route_default_vr='.'.join(self.tb_params[c[0]].split('.')[0:-1])+'.0/'+c[1]
        self.bgp_learned_route_default2_sp='.'.join(self.tb_params[f[0]].split('.')[0:-1])+'.0/'+f[1]
        self.bgp_learned_route_default_subsh_vr='.'.join(self.tb_params[g[0]].split('.')[0:-1])+'.0/'+g[1]
        self.default2_local_lan='.'.join(self.tb_params[h[0]].split('.')[0:-1])+'.0/'+h[1]
        self.default2_local_wan='.'.join(self.tb_params[i[0]].split('.')[0:-1])+'.0/'+i[1]
        self.bgp_config_default2={'asn':'200','rtr_id':(lab_credentials.get('ip_1680'))}
        self.bgp_config_default2_neigh1={"remote_as": 300, 'n_ip' : self.tb_params[self.bgp_default2[3]]}
        self.bgp_config_default2_vr=['router bgp 300', ' bgp log-neighbor-changes', 'redistribute connected', ' neighbor {} remote-as 200'.format(self.tb_params[self.bgp_default2[2]]), 'exit', 'exit']
        k=self.drive_data['ecvb_lan0_tg']
        l=self.drive_data['ecvb_lan2_vr']
        self.static_route_default=[(lab_credentials.get('ip_0266') + '/24'), self.tb_params[k[1]]]
        self.static_route_red=[(lab_credentials.get('ip_0220') + '/24'), self.tb_params[l[1]]]
        self.vr_interface_down=['interface {}'.format(l[0]), 'shutdown', 'exit', 'exit']
        self.vr_interface_up=['interface {}'.format(l[0]), 'no shutdown', 'exit', 'exit']
        self.tg_interface_down='ifdown {}'.format(k[0])
        self.tg_interface_up='ifup {}'.format(k[0])

    def test_AutoAdverdise_lan_wan(self):
        self.step.genStep('Update route redistribution configuration page')
        self.ConfigSubnetshare(self.sps[self.sp_ix_d])
        self.ConfigSubnetshare(self.sps[self.sp_ix_d2])
        self.step.genStep('Clear old BGP configuration on VR')
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.clear_bgp(VR=self.vrs[self.vr_ix_d2])
        self.step.genStep('Clear old BGP configuration on appliance')
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_d2])
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d2],'')
        self.step.genStep('Configure BGP')
        self.configbgp(self.sps[self.sp_ix_d2],**self.bgp_config_default2)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_d2],**self.bgp_config_default2_neigh1)
        self.ConfigVR(self.bgp_config_default2_vr,VR=self.vrs[self.vr_ix_d2])
        self.show_vr_config(self.vrs[self.vr_ix_d2])
        self.step.genStep('Validate BGP peering status')
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_default2[3]],appliance=self.spsessions[self.sp_ix_d2],retry=20))
        self.step.genStep('Create static route on appliance')
        self.create_static_route(self.sps[self.sp_ix_d2],subnet=self.static_route_default[0],nhop=self.static_route_default[1])
        time.sleep(30)
        self.step.genStep('Verify static route status on appliance')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.static_route_default[0],**{'state': 'UP'}))
        self.step.genStep('Verify static route is redistributed to VR')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.static_route_default[0]))
        self.step.genStep('Bring down static route next hop')
        #self.ConfigVR(self.vr_interface_down,VR=self.vrs[self.vr_ix_r2])
        self.tgs[0]['tgsess'].execute(self.tg_interface_down)
        logging.info("Wait for 60 sec")
        time.sleep(60)
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.static_route_default[0],**{'state': 'DOWN'}))
        time.sleep(30)
        self.step.genStep('Verify static route is not redistributed to VR')
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.static_route_default[0],1,1))
        self.step.genStep('Verify static route is not subshared')
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.static_route_default[0],1,1))
        self.step.genStep("Verify other route's redistribution are not affected due to static route next hop down")
        self.step.genStep('Route learning validation')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_vr))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.default2_local_wan))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.default2_local_lan))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_subsh_vr))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.default2_local_lan))
        self.step.genStep('Bring UP static route next hop')
        #self.ConfigVR(self.vr_interface_up,VR=self.vrs[self.vr_ix_r2])
        self.tgs[0]['tgsess'].execute(self.tg_interface_up)
        self.step.genStep('Verify static route status on appliance')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.static_route_default[0],**{'state': 'UP'}))
        self.step.genStep('Disable Automatically adverdise local lan subnet')
        self.ConfigSubnetshare(self.sps[self.sp_ix_d2],add_local_lan='false')
        logging.info("Wait for 40 sec")
        time.sleep(40)
        self.step.genStep('Verify local lan routes are not adverdised to VR')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_vr))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.default2_local_wan))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.default2_local_lan,1,1))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.bgp_learned_route_default_subsh_vr))
        self.step.genStep('Route learning validation on appliance')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.default2_local_lan,1,1))
        self.step.genStep('Verify static route is redistributed to VR')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.static_route_default[0]))
        self.step.genStep('Disable Automatically adverdise local wan subnet and enable Automatically adverdise local lan subnet')
        self.ConfigSubnetshare(self.sps[self.sp_ix_d2],add_local_wan='false')
        logging.info("Wait for 20 sec")
        time.sleep(20)
        self.step.genStep('Verify local wan routes are not adverdised to VR')
        # Removing the below Route verification after confirming behaviour with Mahendra
        # assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],
        # self.bgp_learned_route_default_vr))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_d2],
                                          self.bgp_learned_route_default_vr))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.default2_local_lan))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.default2_local_wan,1,1))
        #assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],
        # self.bgp_learned_route_default_vr))
        self.step.genStep('Route learning validation on appliance')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d2],self.bgp_learned_route_default2_sp,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],self.default2_local_wan,1,1))
        self.step.genStep('Verify static route is redistributed to VR')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d2],self.static_route_default[0]))

    def after(self):
        #self.ConfigVR(self.vr_interface_up,VR=self.vrs[self.vr_ix_r2])
        self.tgs[0]['tgsess'].execute(self.tg_interface_up)
        self.ConfigSubnetshare(self.sps[self.sp_ix_d])
        self.ConfigSubnetshare(self.sps[self.sp_ix_d2])
        self.step.genStep('Clear BGP configuration')
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.clear_bgp(VR=self.vrs[self.vr_ix_d2])
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_d2])
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d2],'')
        self.delete_static_routes(self.sps[self.sp_ix_d])
        self.delete_static_routes(self.sps[self.sp_ix_d2])

