import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_multivrf_AD_metric,
    pytest.mark.bgp_vrf,
    pytest.mark.bgp_phase2,
    pytest.mark.bgp_cfd
]
class test_multivrf_AD_metric(SystemVxoaBGPvrf, TestCase):
    '''
    This script validate below use case
    #TE-746: Automation for VXOA-56969 Change in AD doesn't change metric value unless BGP hard reset
    #Route learning and redistribution behaviour when routes having different AD, same AD and different metric
    Steps:
         #Configure EBGP peering on vrf Red between SP2 and VR(peer1)
         #Configure EBGP peering on vrf Red between SP2 and VR(peer2)
         #Configure same static route on SP1 and VR(peer2)
         #SP2 should have same route with different AD and metric
               >Ensure SP1 subnet shares static route and SP2 learns with proper AD and metric
               >Ensure VR(peer2) redistribute static route and SP2 learns with proper AD and metric
         #SP2 should redistribute best route: learned from SP1(subnet shared) to EBGP peer1
         #Now change EBGP AD to 10 and check the behaviour : SP2 should redistribute best route- learned from SP1(subnet shared) to EBGP peer1
         #Now change static route metric to higher value and check the route redistribution: SP2 should redistribute best route- learned from EBGP peer2 as it's metric is lower than subnet shared static route and both AD is same
         #Now disable and enable EBGP. Check #TE-746: Automation for VXOA-56969 Change in AD doesn't change metric value unless BGP hard reset

    author: vnatarajan
    '''
    def init(self):
        self.bgp_default=self.drive_data['Bgp_default']
        self.sp_ix_d=int(self.bgp_default[0])
        self.bgp_red=self.drive_data['Bgp_red']
        self.bgp_red2=self.drive_data['Bgp_red2']
        self.sp_ix_r=int(self.bgp_red[0])
        self.sp_ix_r2=int(self.bgp_red2[0])
        self.vr_ix_r=int(self.bgp_red[1])
        self.vr_ix_r2=int(self.bgp_red2[1])
        self.bgp_config_red={'asn':'100','rtr_id':(lab_credentials.get('ip_0013'))}
        self.bgp_config_red_neigh1={"remote_as": 200,'n_ip' : self.tb_params[self.bgp_red[3]]}
        self.bgp_config_red2_neigh1={"remote_as": 400, 'n_ip' : self.tb_params[self.bgp_red2[3]]}
        self.bgp_config_red_vr=['router bgp 200', ' bgp log-neighbor-changes', 'redistribute connected', 'redistribute static', 'neighbor {} remote-as 100'.format(self.tb_params[self.bgp_red[2]]), 'exit', 'exit']
        self.bgp_config_red2_vr=['router bgp 400', ' bgp log-neighbor-changes', 'redistribute connected', 'redistribute static', 'neighbor {} remote-as 100'.format(self.tb_params[self.bgp_red2[2]]), 'exit', 'exit']
        a=self.drive_data['Bgp_red_learned_nw_appliance']
        b=self.drive_data['Bgp_red2_learned_nw_appliance']
        c=self.drive_data['Bgp_red2_np']
        self.bgp_learned_route_red_sp='.'.join(self.tb_params[a[0]].split('.')[0:-1])+'.0/'+a[1]
        self.bgp_learned_route_red2_sp='.'.join(self.tb_params[b[0]].split('.')[0:-1])+'.0/'+b[1]
        self.static_nw=(lab_credentials.get('ip_0220') + '/24')
        self.static_route_red2=[('ip route {} 255.255.255.0 {}').format(self.static_nw.split('/')[0],self.tb_params[c[0]])]
        self.static_route_red2_unconfig=[('no ip route {} 255.255.255.0').format(self.static_nw.split('/')[0]), 'exit']
        self.admindistance_config={'sub_shared': 10, 'sub_shared_bgp': 15, 'sub_shared_ospf': 15, 'ospf': 110, 'ibgp': 200, 'ebgp': 20, 'local': 1}

    def test_multivrf_AD_metric(self):
        self.step.genStep("Clear BGP configuration on VR")
        self.clear_bgp(VR=self.vrs[self.vr_ix_r])
        self.clear_bgp(VR=self.vrs[self.vr_ix_r2])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_d],'Red')
        self.DisableBGP(self.sps[self.sp_ix_r])
        self.DisableBGP(self.sps[self.sp_ix_r],'Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'','Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'','Red')
        self.step.genStep("Configure default AD on both appliance")
        self.set_admindistance(self.sps[self.sp_ix_d],self.admindistance_config)
        self.set_admindistance(self.sps[self.sp_ix_r],self.admindistance_config)
        self.step.genStep("Configure static route in VR(peer2) connected on vrf Red")
        self.ConfigVR(self.static_route_red2,VR=self.vrs[self.vr_ix_r2])
        self.step.genStep("Configure BGP on Appliance. Peer1")
        self.configbgp(self.sps[self.sp_ix_r],'Red',**self.bgp_config_red)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_r],vrfname='Red',**self.bgp_config_red_neigh1)
        self.step.genStep("Configure BGP on VR. Peer1")
        self.ConfigVR(self.bgp_config_red_vr,VR=self.vrs[self.vr_ix_r])
        self.show_vr_config(self.vrs[self.vr_ix_r])
        self.step.genStep("Validate BGP status. Peer1")
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_red[3]],appliance=self.spsessions[self.sp_ix_r],vrf_name='Red',retry=20))
        self.step.genStep("Configure BGP on Appliance. Peer2")
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_r2],vrfname='Red',**self.bgp_config_red2_neigh1)
        self.step.genStep("Configure BGP on VR. Peer2")
        self.ConfigVR(self.bgp_config_red2_vr,VR=self.vrs[self.vr_ix_r2])
        self.show_vr_config(self.vrs[self.vr_ix_r2])
        self.step.genStep("Validate BGP status. Peer2")
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_red2[3]],appliance=self.spsessions[self.sp_ix_r2],vrf_name='Red',retry=20))
        self.step.genStep('Create static route on appliance on red vrf')
        self.create_static_route(self.sps[self.sp_ix_d],'Red',subnet=self.static_nw)
        time.sleep(20)
        self.step.genStep('Verify static route status on appliance SP1')
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.static_nw,'Red',**{'state': 'UP'}))
        self.step.genStep('Ensure static route is subshared to appliance SP2')
        assert_true(self.verify_routes(self.sps[self.sp_ix_r2],self.static_nw,'Red',**{'state': 'UP', 'metric' : 50, 'adminDistance' : 10}))
        self.step.genStep('Ensure SP2 also learns same static route from eBGP peer2')
        assert_true(self.verify_routes(self.sps[self.sp_ix_r2],self.static_nw,'Red',**{'learned_bgp': 'True', 'state': 'UP', 'adminDistance' : 20, 'metric' : 70}))
        self.step.genStep("Ensure SP2 redistribute static subshared route as its AD is low")
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.static_nw))
        assert_equal(self.GetASPath(self.vrs[self.vr_ix_r],self.static_nw),str(self.bgp_config_red['asn']))
        self.step.genStep("Verify appliance learns route from both eBGP peers")
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_r2],self.bgp_learned_route_red2_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep("Verify appliance subnet shares route learned from both eBGP peers")
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red2_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep("Validate route learned by both eBGP peers")
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red2_sp))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r2],self.bgp_learned_route_red_sp))
        self.step.genStep("Change AD value of EBGP to 10")
        self.admindistance_config.update({'ebgp': 10})
        self.set_admindistance(self.sps[self.sp_ix_r2],self.admindistance_config)
        self.step.genStep('Ensure SP2 also learns static route from eBGP peer2')
        assert_true(self.verify_routes(self.sps[self.sp_ix_r2],self.static_nw,'Red',**{'learned_bgp': 'True', 'state': 'UP', 'adminDistance' : 10}))
        self.step.genStep("Ensure SP2 redistribute static subshared route as its metric is low compared to EBGP metric")
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.static_nw))
        assert_equal(self.GetASPath(self.vrs[self.vr_ix_r],self.static_nw),str(self.bgp_config_red['asn']))
        #assert_equal(self.GetASPath(self.vrs[self.vr_ix_r],self.static_nw),str(self.bgp_config_red['asn'])+' '+str(self.bgp_config_red2_neigh1["remote_as"]))
        self.step.genStep("Verify appliance learns route from both eBGP peers")
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_r2],self.bgp_learned_route_red2_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep("Verify appliance subnet shares route learned from both eBGP peers")
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red2_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep("Validate route learned by both eBGP peers")
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red2_sp))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r2],self.bgp_learned_route_red_sp))
        self.step.genStep("Change metric of static route in appliance: SP1 ")
        self.create_static_route(self.sps[self.sp_ix_d],'Red',subnet=self.static_nw, metric=100)
        time.sleep(30)
        self.step.genStep('Ensure static route is subshared to appliance SP2')
        assert_true(self.verify_routes(self.sps[self.sp_ix_r2],self.static_nw,'Red',**{'state': 'UP', 'metric' : 100, 'adminDistance' : 10}))
        self.step.genStep('Ensure SP2 also learns static route from eBGP peer2')
        assert_true(self.verify_routes(self.sps[self.sp_ix_r2],self.static_nw,'Red',**{'learned_bgp': 'True', 'state': 'UP', 'adminDistance' : 10}))
        self.step.genStep("Ensure SP2 redistribute EBGP  route as its metric is low compared to static subshared route metric")
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.static_nw))
        assert_equal(self.GetASPath(self.vrs[self.vr_ix_r],self.static_nw),str(self.bgp_config_red['asn'])+' '+str(self.bgp_config_red2_neigh1["remote_as"]))
        self.step.genStep("Verify appliance learns route from both eBGP peers")
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_r2],self.bgp_learned_route_red2_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep("Verify appliance subnet shares route learned from both eBGP peers")
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red2_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep("Validate route learned by both eBGP peers")
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red2_sp))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r2],self.bgp_learned_route_red_sp))
        self.step.genStep("Verify TE-746")
        self.step.genStep('Metric of EBGP learned route should be 70 as per design: Old AD(20) + Default metric(50)')
        assert_true(self.verify_routes(self.sps[self.sp_ix_r2],self.static_nw,'Red',**{'learned_bgp': 'True', 'state': 'UP', 'adminDistance' : 10, 'metric' : 70}))
        self.step.genStep('After BGP restart, metric value should be recalculated with new metric: New AD(10) + Default metric(50)')
        self.DisableBGP(self.sps[self.sp_ix_r],'Red')
        time.sleep(10)
        self.configbgp(self.sps[self.sp_ix_r],'Red',**self.bgp_config_red)
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_red[3]],appliance=self.spsessions[self.sp_ix_r],vrf_name='Red',retry=20))
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_red2[3]],appliance=self.spsessions[self.sp_ix_r2],vrf_name='Red',retry=20))
        assert_true(self.verify_routes(self.sps[self.sp_ix_r2],self.static_nw,'Red',**{'learned_bgp': 'True', 'state': 'UP', 'adminDistance' : 10, 'metric' : 60}))
        self.step.genStep('Ensure SP2 also learns static route from eBGP peer2')
        assert_true(self.verify_routes(self.sps[self.sp_ix_r2],self.static_nw,'Red',**{'learned_bgp': 'True', 'state': 'UP', 'adminDistance' : 10}))
        self.step.genStep("Ensure SP2 redistribute EBGP  route as its metric is low compared to static subshared route metric")
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.static_nw))
        assert_equal(self.GetASPath(self.vrs[self.vr_ix_r],self.static_nw),str(self.bgp_config_red['asn'])+' '+str(self.bgp_config_red2_neigh1["remote_as"]))
        self.step.genStep("Verify appliance learns route from both eBGP peers")
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_r2],self.bgp_learned_route_red2_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep("Verify appliance subnet shares route learned from both eBGP peers")
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_d],self.bgp_learned_route_red2_sp,'Red',**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep("Validate route learned by both eBGP peers")
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red2_sp))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r2],self.bgp_learned_route_red_sp))


    def after(self):
        self.step.genStep("Clear configuration")
        self.admindistance_config={'sub_shared': 10, 'sub_shared_bgp': 15, 'sub_shared_ospf': 15, 'ospf': 110, 'ibgp': 200, 'ebgp': 20, 'local': 1}
        self.ConfigVR(self.static_route_red2_unconfig,VR=self.vrs[self.vr_ix_r2])
        self.set_admindistance(self.sps[self.sp_ix_r2],self.admindistance_config)
        self.clear_bgp(VR=self.vrs[self.vr_ix_r])
        self.clear_bgp(VR=self.vrs[self.vr_ix_r2])
        self.DisableBGP(self.sps[self.sp_ix_r])
        self.DisableBGP(self.sps[self.sp_ix_r],'Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'','Red')
        self.delete_static_routes(self.sps[self.sp_ix_r],'Red')
        self.delete_static_routes(self.sps[self.sp_ix_d], 'Red')
