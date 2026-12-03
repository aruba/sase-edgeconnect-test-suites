import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress


pytestmark = [
    pytest.mark.systemtest_ebgp_ecmp_pathselection,
    pytest.mark.bgp_ecmp_ospf,
    pytest.mark.bgp_ecmp
]
class test_ebgp_ecmp_pathselection(SystemVxoaBGPCFD, TestCase):
    '''
    Steps:
    author: vnatarajan
    '''
    def init(self):
        self.bgp_sp1=self.drive_data['Bgp_sp1']
        self.bgp_sp2=self.drive_data['Bgp_sp2']
        self.bgp_sp2_2=self.drive_data['Bgp_sp2_2']
        self.bgp_sp_ix=int(self.bgp_sp1[0])
        self.bgp_sp2_ix=int(self.bgp_sp2[0])
        self.bgp_sp2_2_ix=int(self.bgp_sp2_2[0])
        self.sp1_vr_ix=int(self.bgp_sp1[1])
        self.sp2_vr_ix=int(self.bgp_sp2[1])
        self.sp2_vr2_ix=int(self.bgp_sp2_2[1])
        self.bgp_config_sp2={'asn':'650','rtr_id':(lab_credentials.get('ip_0013'))}
        self.bgp_config_sp2_neigh={"remote_as": 1700,'n_ip' : self.tb_params[self.bgp_sp2[3]]}
        self.bgp_config_sp2_neigh2={"remote_as": 1700, 'n_ip' : self.tb_params[self.bgp_sp2_2[3]]}
        self.bgp_config_sp2_vr=['router bgp 1700', 'bgp log-neighbor-changes', 'redistribute connected', 'redistribute static', 'neighbor {} remote-as 650'.format(self.tb_params[self.bgp_sp2[2]]), 'exit', 'exit']
        self.bgp_config_sp2_vr2=['router bgp 1700', ' bgp log-neighbor-changes', 'redistribute connected', 'redistribute static', 'neighbor {} remote-as 650'.format(self.tb_params[self.bgp_sp2_2[2]]), 'neighbor {} route-map match_ecmp out'.format(self.tb_params[self.bgp_sp2_2[2]]), 'exit', 'exit']
        self.bgp_ecmp_route=self.drive_data['ecmp_route']
        self.ecmp_dest=self.drive_data['ecmp_dest']
        self.ecmp_path=self.drive_data['ecmp_path']
        self.bgp_ecmp_route=self.drive_data['ecmp_route']
        if not isinstance(self.bgp_ecmp_route[2], dict):
            a=json.loads(self.bgp_ecmp_route[2].replace("'", "\""))
            a['peer1Nh']=self.tb_params[a['peer1Nh']]
            a['peer2Nh']=self.tb_params[a['peer2Nh']]
            self.bgp_ecmp_route[2]=a
        self.ecmp_route_peer1=['ip route  {1} {2} {0}'.format(self.bgp_ecmp_route[2]['peer1Nh'],*self.bgp_ecmp_route), 'exit']
        self.ecmp_route_peer2=['ip route  {1} {2} {0}'.format(self.bgp_ecmp_route[2]['peer2Nh'],*self.bgp_ecmp_route), 'exit']
        b=self.drive_data['Bgp_sp2_local_lan']
        c=self.drive_data['Bgp_sp2_local_wan']
        d=self.drive_data['Bgp_sp1_local_wan']
        e=self.drive_data['Bgp_sp2_peerVR']
        f=self.drive_data['Bgp_sp2_2_peerVR']
        g=self.drive_data['Bgp_sp1_local_lan']
        self.sp2_local_lan=str(ipaddress.ip_network(str(self.tb_params[b[0]]+'/'+b[1]),strict=False))
        self.sp2_local_wan=str(ipaddress.ip_network(str(self.tb_params[c[0]]+'/'+c[1]),strict=False))
        self.sp1_local_wan=str(ipaddress.ip_network(str(self.tb_params[d[0]]+'/'+d[1]),strict=False))
        self.bgp_ecmp_nw=str(ipaddress.ip_network(str(self.bgp_ecmp_route[0]+'/'+self.bgp_ecmp_route[1]),strict=False))
        self.sp2_peerVR_connctd_nw=str(ipaddress.ip_network(str(self.tb_params[e[0]]+'/'+e[1]),strict=False))
        self.sp2_2_peerVR_connctd_nw=str(ipaddress.ip_network(str(self.tb_params[f[0]]+'/'+f[1]),strict=False))
        self.sp1_local_lan=str(ipaddress.ip_network(str(self.tb_params[g[0]]+'/'+g[1]),strict=False))
        self.access_list_cnfg1=['ip access-list standard match_ecmp', ('permit {} 0.0.0.255').format(self.bgp_ecmp_nw.split('/')[0]), ('permit {} 0.0.0.255').format(self.sp2_2_peerVR_connctd_nw.split('/')[0]), 'end']
        self.access_list_cnfg2=['ip access-list standard allow_all', 'permit any', 'end']
        self.routemap_config_sp2_vr2=['no route-map match_ecmp', 'route-map match_ecmp permit 10', 'match ip address match_ecmp', 'route-map match_ecmp  permit 20', 'match ip addres allow_all', 'end']
        self.rtmp_vr_config={'Higher_metric':['no route-map match_ecmp', 'route-map match_ecmp permit 10', 'match ip address match_ecmp', 'set metric 100',  'route-map match_ecmp  permit 20', 'match ip addres allow_all', 'end'], 'Lower_local_pref' : ['no route-map match_ecmp', 'route-map match_ecmp permit 10', 'match ip address match_ecmp', 'set local-preference 60','route-map match_ecmp  permit 20', 'match ip addres allow_all', 'end'], 'Longer_AsPath' : ['no route-map match_ecmp', 'route-map match_ecmp permit 10', 'match ip address match_ecmp', 'set as-path prepend 768', 'route-map match_ecmp  permit 20', 'match ip addres allow_all', 'end']}
        self.rtmp_vr_config={'Higher_metric':['no route-map match_ecmp', 'route-map match_ecmp permit 10', 'match ip address match_ecmp', 'set metric 100',  'route-map match_ecmp  permit 20', 'match ip addres allow_all', 'end'], 'Longer_AsPath' : ['no route-map match_ecmp', 'route-map match_ecmp permit 10', 'match ip address match_ecmp', 'set as-path prepend 768', 'route-map match_ecmp  permit 20', 'match ip addres allow_all', 'end']}

    def test_ebgp_ecmp_pathselection(self):
        self.step.genStep("Kill all ping process in tg")
        self.tgs[0]['tgsess'].execute('killall ping')
        self.step.genStep("Clear BGP configuration on VR")
        self.clear_bgp(VR=self.vrs[self.sp2_vr_ix])
        self.clear_bgp(VR=self.vrs[self.sp2_vr2_ix])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DisableBGP(self.sps[self.bgp_sp_ix])
        self.DisableBGP(self.sps[self.bgp_sp2_ix])
        self.DeleteBGPNeighbor(self.sps[self.bgp_sp_ix],'')
        self.DeleteBGPNeighbor(self.sps[self.bgp_sp2_ix],'')
        self.step.genStep("Configure ECMP route on VR. Peer1")
        self.ConfigVR(self.ecmp_route_peer1,VR=self.vrs[self.sp2_vr_ix])
        self.step.genStep("Configure ECMP route on VR. Peer2")
        self.ConfigVR(self.ecmp_route_peer2,VR=self.vrs[self.sp2_vr2_ix])
        self.step.genStep("Enable ECMP")
        self.ConfigEcmp(self.sps[self.bgp_sp2_ix])
        self.step.genStep("Configure BGP on Appliance. Peer1")
        self.configbgp(self.sps[self.bgp_sp2_ix],**self.bgp_config_sp2)
        self.ConfigBGPNeighbour(self.sps[self.bgp_sp2_ix],**self.bgp_config_sp2_neigh)
        self.step.genStep("Configure BGP on VR. Peer1")
        self.ConfigVR(self.bgp_config_sp2_vr,VR=self.vrs[self.sp2_vr_ix])
        self.show_vr_config(self.vrs[self.sp2_vr_ix])
        self.step.genStep("Validate BGP status. Peer1")
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_sp2[3]],appliance=self.spsessions[self.bgp_sp2_ix],retry=20))
        self.step.genStep("Configure BGP on Appliance. Peer2")
        self.ConfigBGPNeighbour(self.sps[self.bgp_sp2_2_ix],**self.bgp_config_sp2_neigh2)
        self.step.genStep("Configure BGP on VR. peer 2")
        self.ConfigVR(self.access_list_cnfg1,VR=self.vrs[self.sp2_vr2_ix])
        self.ConfigVR(self.access_list_cnfg2,VR=self.vrs[self.sp2_vr2_ix])
        self.ConfigVR(self.routemap_config_sp2_vr2,VR=self.vrs[self.sp2_vr2_ix])
        self.ConfigVR(self.bgp_config_sp2_vr2,VR=self.vrs[self.sp2_vr2_ix])
        self.show_vr_config(self.vrs[self.sp2_vr2_ix])
        self.step.genStep("Validate BGP status. Peer2")
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_sp2_2[3]],appliance=self.spsessions[self.bgp_sp2_2_ix],retry=20))
        self.validate_ecmp_route('Yes')
        for test,config in list(self.rtmp_vr_config.items()):
            self.step.genStep("Configure Appliance to Peer2 path attribute: {}".format(test))
            self.ConfigVR(config,VR=self.vrs[self.sp2_vr2_ix])
            self.step.genStep("Wait for 30 sec for route updates to happen")
            time.sleep(30)
            self.validate_ecmp_route()
            assert_true(self.verify_routes(self.sps[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'learned_bgp': 'True', 'state': 'UP', 'nextHop' : self.tb_params[self.bgp_sp2[3]]}))
            assert_false(self.verify_routes(self.sps[self.bgp_sp2_ix],self.bgp_ecmp_nw,1,1,**{'learned_bgp': 'True', 'state': 'UP', 'nextHop' : self.tb_params[self.bgp_sp2_2[3]]}))
            self.validate_route()

            self.step.genStep("Configure both BGP path attribute such that ECMP is enabled")
            self.ConfigVR(self.routemap_config_sp2_vr2,VR=self.vrs[self.sp2_vr2_ix])
            self.step.genStep("Wait for 30 sec for route update")
            time.sleep(30)
            self.validate_ecmp_route('Yes')
            self.step.genStep("Verify appliance learns same network from 2 BGP peer and install it on subnet table")
            assert_true(self.verify_routes(self.sps[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'learned_bgp': 'True', 'state': 'UP', 'nextHop' : self.tb_params[self.bgp_sp2[3]]}))
            assert_true(self.verify_routes(self.sps[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'learned_bgp': 'True', 'state': 'UP', 'nextHop' : self.tb_params[self.bgp_sp2_2[3]]}))
            self.validate_route()

        self.step.genStep("Configure BGP peering with different ASN(peer1 and peer having different ASN) and check ECMP behaviour")
        self.bgp_config_sp2_neigh2={"remote_as": 1800, 'n_ip' : self.tb_params[self.bgp_sp2_2[3]]}
        self.bgp_config_sp2_vr2=['router bgp 1800', ' bgp log-neighbor-changes', 'redistribute connected', 'redistribute static', 'neighbor {} remote-as 650'.format(self.tb_params[self.bgp_sp2_2[2]]), 'end']
        self.DeleteBGPNeighbor(self.sps[self.bgp_sp_ix],self.tb_params[self.bgp_sp2_2[3]])
        self.clear_bgp(VR=self.vrs[self.sp2_vr2_ix])
        self.step.genStep("Configure BGP on Appliance with different peer ASN. Peer2")
        self.ConfigBGPNeighbour(self.sps[self.bgp_sp2_2_ix],**self.bgp_config_sp2_neigh2)
        self.step.genStep("Configure BGP on VR. peer 2")
        self.ConfigVR(self.bgp_config_sp2_vr2,VR=self.vrs[self.sp2_vr2_ix])
        self.show_vr_config(self.vrs[self.sp2_vr2_ix])
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_sp2_2[3]],appliance=self.spsessions[self.bgp_sp2_2_ix],retry=20))
        self.step.genStep("Wait for 30 sec for route update")
        time.sleep(30)
        self.validate_ecmp_route()
        assert_true(self.verify_routes(self.sps[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'learned_bgp': 'True', 'state': 'UP'}))
        self.validate_route()


    def validate_ecmp_route(self, ecmp='No'):
        self.step.genStep("Verify appliance BGP route table for ECMP entries")
        assert_true(self.verify_bgp_route_table(self.spsessions[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'ECMP': ecmp, 'Next_Hop_Addr':self.tb_params[self.bgp_sp2[3]]}))
        assert_true(self.verify_bgp_route_table(self.spsessions[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'ECMP': ecmp, 'Next_Hop_Addr':self.tb_params[self.bgp_sp2_2[3]]}))


    def validate_route(self):
        self.step.genStep("Verify appliance learns routes from BGP peer")
        assert_true(self.verify_routes(self.sps[self.bgp_sp2_ix],self.sp2_peerVR_connctd_nw,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.bgp_sp2_ix],self.sp2_2_peerVR_connctd_nw,**{'learned_bgp':'True', 'state': 'UP'}))
        self.step.genStep("Verify appliance redistribute its local routes to BGP peer")
        assert_true(self.verify_VR_routes(self.vrs[self.sp2_vr2_ix], self.sp2_local_lan))
        assert_true(self.verify_VR_routes(self.vrs[self.sp2_vr2_ix], self.sp2_local_wan))
        assert_true(self.verify_VR_routes(self.vrs[self.sp2_vr_ix],self.sp2_local_lan))
        assert_true(self.verify_VR_routes(self.vrs[self.sp2_vr_ix],self.sp2_local_wan))
        self.step.genStep("Verify appliance redistribute its sdwan learned routes to BGP peer")
        assert_true(self.verify_VR_routes(self.vrs[self.sp2_vr2_ix], self.sp1_local_wan))
        assert_true(self.verify_VR_routes(self.vrs[self.sp2_vr_ix],self.sp1_local_wan))
        assert_true(self.verify_VR_routes(self.vrs[self.sp2_vr2_ix], self.sp1_local_lan))
        assert_true(self.verify_VR_routes(self.vrs[self.sp2_vr_ix],self.sp1_local_lan))
        self.step.genStep("Verify appliance subnet shares routes learned through BGP")
        assert_true(self.verify_routes(self.sps[self.bgp_sp_ix],self.bgp_ecmp_nw,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.bgp_sp_ix],self.sp2_peerVR_connctd_nw,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.bgp_sp_ix],self.sp2_2_peerVR_connctd_nw,**{'learned_bgp': 'True', 'state': 'UP'}))

    def after(self):
        try:
            self.step.genStep("Clear configuration")
            self.tgs[0]['tgsess'].execute('killall ping')
            self.step.genStep("Disable ECMP")
            self.ConfigEcmp(self.sps[self.bgp_sp2_ix],'false')
            self.step.genStep("Clear BGP configuration on VR")
            self.clear_bgp(VR=self.vrs[self.sp2_vr_ix])
            self.clear_bgp(VR=self.vrs[self.sp2_vr2_ix])
            self.step.genStep("Clear BGP configuration on Appliance")
            self.DisableBGP(self.sps[self.bgp_sp_ix])
            self.DisableBGP(self.sps[self.bgp_sp2_ix])
            self.DeleteBGPNeighbor(self.sps[self.bgp_sp_ix],'')
            self.DeleteBGPNeighbor(self.sps[self.bgp_sp2_ix],'')
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.tgs[1]['tgsess'].execute("sysctl -w net.ipv4.conf.all.rp_filter=1")
            self.tgs[2]['tgsess'].execute("sysctl -w net.ipv4.conf.all.rp_filter=1")
            self.tgs[3]['tgsess'].execute("sysctl -w net.ipv4.conf.all.rp_filter=1")
