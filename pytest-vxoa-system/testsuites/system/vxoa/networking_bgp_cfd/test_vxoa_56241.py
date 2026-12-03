import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VXOA_56241,
    pytest.mark.bgp_cfd_nonvrf
]
class test_VXOA_56241(SystemVxoaBGPCFD, TestCase):
    '''
      VXOA-56241 : Local BGP-PE route advertised to BGP peer despite SD-WAN fabric route being better route

      Steps Followed in the script:
      #Configure OSPF between SP2 and LAN side VR
      #Enable subnet sharing and permit OSPF routes redistribution in SP2 
      #Set Admindistance "sub_shared_ospf": 20, 'ebgp': 20, and 'local': 20 in SP1
      #Configure BGP branch peer between SP1 and Lan side VR
      #Configure BGP PE peer between SP1 and WAN side VR
      #Configure static route in SP1 WAN side BGP peer where static route should be same as OSPF learned route
      #Ensure subshared ospf route has lower metric than route learned from WAN side BGP PE peer in SP1
      #Verify whether SP1 learns route from LAN side VR through OSPF and redistribute to SP2
      #Verify whether SP1 learns static route configured on VR(WAN side BGP peer)
      #Ensure SP1 redistribute lower metric route(learned by "sub_shared_ospf") to LAN side BGP peer
      #Admindown BGP PE peer 
      #Configure static route with metric 100 on SP1 where static route should be same as OSPF learned route
      #Ensure SP1 redistribute lower metric route(learned by "sub_shared_ospf") to LAN side BGP peer
      
    '''
    def init(self):
        self.vr_names=self.drive_data['VR_list_vxoa_56241']
        self.bgp_pe=self.drive_data['Bgp_PE']
        self.sp_ix_pe=int(self.bgp_pe[0])
        self.bgp_br=self.drive_data['Bgp_Branch']
        self.sp_ix_br=int(self.bgp_br[0])
        self.vr_ix_pe=int(self.bgp_pe[1])
        self.vr_ix_br=int(self.bgp_br[1])
        self.ospf_remote=self.drive_data['OSPF_Remote']
        self.sp_ix_ospf=int(self.ospf_remote[0])
        self.vr_ix_ospf=int(self.ospf_remote[1])
        self.bgp_config={'asn':'100','rtr_id':(lab_credentials.get('ip_0013'))}
        self.bgp_config_neigh_pe={'remote_as': 200,'n_ip' : self.tb_params[self.bgp_pe[3]], 'type': 'PE-router', 'rtmap_inbound' : 'default_rtmap_bgp_inbound_pe', 'rtmap_outbound' : 'default_rtmap_bgp_outbound_pe'}
        self.bgp_config_neigh_br={"remote_as": 400, 'n_ip' : self.tb_params[self.bgp_br[3]]}
        self.bgp_config_vr_pe=['router bgp 200', ' bgp log-neighbor-changes', 'redistribute static', ' neighbor {} remote-as 100'.format(self.tb_params[self.bgp_pe[2]]), 'exit', 'exit']
        self.bgp_config_vr_br=['router bgp 400', ' bgp log-neighbor-changes', 'redistribute connected', ' neighbor {} remote-as 100'.format(self.tb_params[self.bgp_br[2]]), 'exit', 'exit']
        self.ospf_config_sp={'router_id': (lab_credentials.get('ip_2375')), 'adv_ospf_to_sp': 'enable', 'interfaces': [[self.ospf_remote[2], ('0.0.0.0'), 1, 1, 'enable', 10, 20, 1, 4, ['None'], '']], 'adv_bgp_to_ospf': ['', 2, 60, 8860], 'adv_sp_to_ospf': ['enable', 2, 61, 8861], 'adv_local_to_ospf': ['enable', 2, 62, 8862], 'ospf': 'enable'}
        self.subshare_rtmap_default={'default_rtmap_to_subsh': {'map_type': 'subshare-out', 'self': 'default_rtmap_to_subsh', 'prio': {'65505': {'comment': '', 'set': {'action': 'permit'}, 'self': 65505, 'enabled': True, 'gms_marked': False, 'match': {'src_proto': 'local'}}, '65535': {'comment': '', 'set': {'action': 'permit'}, 'self': 65535, 'enabled': True, 'gms_marked': False, 'match': {'src_proto': 'bgp'}}, '65525': {'comment': '', 'set': {'action': 'permit'}, 'self': 65525, 'enabled': True, 'gms_marked': False, 'match': {'src_proto': 'ospf'}}}}}
        a=self.ospf_remote[3:5]
        b=self.drive_data['Ospf_learned_nw_byappliance']
        c=self.drive_data['Bgp_static_route']
        self.ospf_network='.'.join(self.tb_params[a[0]].split('.')[0:-1])+'.0'
        self.ospf_learned_route='.'.join(self.tb_params[b[0]].split('.')[0:-1])+'.0/'+b[1]
        self.ospf_config_vr=['router ospf 1', ('router-id ' + lab_credentials.get('ip_0120')), 'redistribute connected subnets', 'network {} {} area 0'.format(self.ospf_network,a[1])]
        self.admindistance_config={'sub_shared': 10, 'sub_shared_bgp': 15, 'sub_shared_ospf': 20, 'ospf': 110, 'ibgp': 200, 'ebgp': 20, 'local': 20}
        self.bgp_static=['ip route {} {} {} 100'.format(self.ospf_learned_route.split('/')[0],c[1],self.tb_params[c[2]])]

    def test_VXOA_56241(self):
        self.step.genStep("Clear OSPF configuration on VR")
        self.clear_ospf(self.vrs[self.vr_ix_ospf])
        self.step.genStep("Clear BGP configuration on VR")
        self.clear_bgp(VR=self.vrs[self.vr_ix_pe])
        self.clear_bgp(VR=self.vrs[self.vr_ix_br])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_pe],self.tb_params[self.bgp_pe[3]])
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_br],self.tb_params[self.bgp_br[3]])
        self.step.genStep("Configure Admindistance in SP1")
        self.set_admindistance(self.sps[self.sp_ix_pe],self.admindistance_config)
        self.step.genStep("Configure static route(same route which is learned by ospf) on VR(PE peer).")
        self.ConfigVR(self.bgp_static,self.vrs[self.vr_ix_pe])
        self.step.genStep("Configure ospf on VR")
        self.ConfigVR(self.ospf_config_vr,VR=self.vrs[self.vr_ix_ospf])
        self.step.genStep("Configure ospf on appliance:SP2")
        self.BGPCli.configOSPF(self.sp_ix_ospf,self.spsessions[self.sp_ix_ospf],self.ospf_config_sp)
        self.step.genStep("Permit OSPF in default_rtmap_to_subsh and enable subnet share in SP2")
        self.ConfigureSubnetShareRoutemap(self.sp_ix_ospf,self.subshare_rtmap_default)
        self.ConfigSubnetshare(self.sps[self.sp_ix_ospf])
        self.step.genStep("Verfiy Appliance learned the route and subshred")
        assert_true(self.verify_routes(self.sps[self.sp_ix_pe],self.ospf_learned_route,20,6,**{'state': 'UP','learned_ospf' : True, 'adminDistance' : '20', 'metric' : '20'}))
        self.step.genStep("Configure BGP on Appliance:SP1")
        self.configbgp(self.sps[self.sp_ix_pe],**self.bgp_config)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_pe],**self.bgp_config_neigh_pe)
        self.step.genStep("Configure BGP on VR")
        self.ConfigVR(self.bgp_config_vr_pe,VR=self.vrs[self.vr_ix_pe])
        self.show_vr_config(self.vrs[self.vr_ix_pe])
        self.step.genStep("Validate BGP status")
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_pe[3]],appliance=self.spsessions[self.sp_ix_pe],retry=20))
        self.step.genStep("Configure BGP on Appliance")
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_br],**self.bgp_config_neigh_br)
        self.step.genStep("Configure BGP on VR")
        self.ConfigVR(self.bgp_config_vr_br,VR=self.vrs[self.vr_ix_br])
        self.show_vr_config(self.vrs[self.vr_ix_br])
        self.step.genStep("Validate BGP status")
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_br[3]],appliance=self.spsessions[self.sp_ix_br],retry=20))
        self.step.genStep("Verify appliance has learned expected route from EBGP peer")
        assert_true(self.verify_routes(self.sps[self.sp_ix_pe],self.ospf_learned_route,**{'state': 'UP','routeType': 'EBGP','peerType' : 'PE', 'adminDistance' : '20', 'metric' : '70'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_pe],self.ospf_learned_route,20,6,**{'state': 'UP','learned_ospf' : True, 'adminDistance' : '20', 'metric' : '20'}))
        self.step.genStep("Verfiy best route is adverdised or not by AS Path")
        assert_equal(self.GetASPath(self.vrs[self.vr_ix_br],self.ospf_learned_route),self.bgp_config['asn'])
        self.step.genStep("Disable BGP peer")
        self.bgp_config_neigh_pe.update({'enable': 'false'})
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_pe],**self.bgp_config_neigh_pe)
        time.sleep(6)
        assert_false(self.verify_routes(self.sps[self.sp_ix_pe],self.ospf_learned_route,4,4,**{'state': 'UP','routeType': 'EBGP','peerType' : 'PE', 'adminDistance' : '20', 'metric' : '70'}))
        self.step.genStep("Configure static route on appliance SP1 and verify route advertised")
        self.create_static_route(self.sps[self.sp_ix_pe],self.ospf_learned_route, metric=100)
        assert_true(self.verify_routes(self.sps[self.sp_ix_pe],self.ospf_learned_route,**{'state': 'UP', 'adminDistance' : '20', 'metric' : '100'}))
        self.step.genStep("Verfiy best route is adverdised or not by metric ")
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_br],self.ospf_learned_route,Metric=20))

    def after(self):
        self.step.genStep("Clear BGP configuration on VR")
        self.clear_bgp(VR=self.vrs[self.vr_ix_pe])
        self.clear_bgp(VR=self.vrs[self.vr_ix_br])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_pe],self.tb_params[self.bgp_pe[3]])
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_br],self.tb_params[self.bgp_br[3]])
        self.step.genStep("Remove OSPF interface on appliance:SP1")
        self.BGPCli.removeExistOSPFInterfaces(self.spsessions[self.sp_ix_ospf])
        self.admindistance_config.update({'sub_shared_ospf': 15,'local': 1})
        self.set_admindistance(self.sps[self.sp_ix_pe],self.admindistance_config)
        self.step.genStep("Remove static route configured on VR(WAN side of SP1)")
        self.bgp_static[0]='no '+self.bgp_static[0]
        self.ConfigVR(self.bgp_static,self.vrs[self.vr_ix_pe])
        self.delete_static_routes(self.sps[self.sp_ix_pe])

