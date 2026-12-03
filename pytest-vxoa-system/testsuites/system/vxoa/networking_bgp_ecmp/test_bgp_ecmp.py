import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress


pytestmark = [
    pytest.mark.systemtest_bgp_ecmp,
    pytest.mark.bgp_ecmp
]
class test_bgp_ecmp(SystemVxoaBGPCFD, TestCase):
    '''
    Steps:
        #Configure iBGP peerig between SP2 and VR5 
        #Configure iBGP peering between SP2 and VR8
        #Enable ECMP
        #Check appliance learns identical routes from 2 peer 
        #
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
        self.bgp_config_sp2={'asn':'100','rtr_id':(lab_credentials.get('ip_0013'))}
        self.bgp_config_sp2_neigh={"remote_as": 100,'n_ip' : self.tb_params[self.bgp_sp2[3]]}
        self.bgp_config_sp2_neigh2={"remote_as": 100, 'n_ip' : self.tb_params[self.bgp_sp2_2[3]]}
        self.bgp_config_sp2_vr=['router bgp 100', 'bgp log-neighbor-changes', 'redistribute connected', 'redistribute static', 'neighbor {} remote-as 100'.format(self.tb_params[self.bgp_sp2[2]]), 'exit', 'exit']
        self.bgp_config_sp2_vr2=['router bgp 100', ' bgp log-neighbor-changes', 'redistribute connected', 'redistribute static', 'neighbor {} remote-as 100'.format(self.tb_params[self.bgp_sp2_2[2]]), 'exit', 'exit']
        self.subshare_routemap={"test_rtmap_to_subsh":{"map_type":"subshare-out","prio":{"65505":{"set":{"action":"permit"},"match":{"src_proto":"local"},"comment":"","gms_marked":'false',"enabled":'true'},"65525":{"set":{"action":"permit"},"match":{"src_proto":"ospf"},"comment":"","gms_marked":'false',"enabled":'true'},"100":{"set":{"metric":"100","action":"permit"},"match":{"prefix":"","comm_flt":"","src_proto":"bgp"},"gms_marked":'false',"enabled":'true'}}}}
        self.bgp_ecmp_route=self.drive_data['ecmp_route']
        a=json.loads(self.bgp_ecmp_route[2].replace("'", "\""))
        a['peer1Nh']=self.tb_params[a['peer1Nh']]
        a['peer2Nh']=self.tb_params[a['peer2Nh']]
        self.bgp_ecmp_route[2]=a
        self.ecmp_route_peer1=['ip route  {1} {2} {0}'.format(a['peer1Nh'],*self.bgp_ecmp_route), 'exit']
        self.ecmp_route_peer2=['ip route  {1} {2} {0}'.format(a['peer2Nh'],*self.bgp_ecmp_route), 'exit']
        self.ecmp_route_peer_unconfig=['no ip route  {1} {2} '.format(a['peer2Nh'],*self.bgp_ecmp_route), 'exit']
        self.ecmp_dest=self.drive_data['ecmp_dest']
        self.ecmp_path=self.drive_data['ecmp_path']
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
        self.routemap_config_sp2_vr2=['no route-map match_ecmp', 'route-map match_ecmp permit 10', 'match ip address match_ecmp', 'set local-preference 60','route-map match_ecmp  permit 20', 'match ip addres allow_all', 'end']


    def test_bgp_ecmp(self):
        self.tgs[0]['tgsess'].execute('killall ping')
        self.step.genStep("Clear BGP configuration on VR")
        self.step.genStep("Enable ECMP")
        self.ConfigEcmp(self.sps[self.bgp_sp2_ix])
        self.clear_bgp(VR=self.vrs[self.sp2_vr_ix])
        self.clear_bgp(VR=self.vrs[self.sp2_vr2_ix])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DisableBGP(self.sps[self.bgp_sp_ix])
        self.DisableBGP(self.sps[self.bgp_sp2_ix])
        self.DeleteBGPNeighbor(self.sps[self.bgp_sp_ix],'')
        self.DeleteBGPNeighbor(self.sps[self.bgp_sp2_ix],'')
        self.step.genStep("Update subshare route map to set metric of BGP route to 100")
        self.ConfigureSubnetShareRoutemap(self.bgp_sp2_ix,self.subshare_routemap)
        self.ConfigSubnetshare(self.sps[self.bgp_sp2_ix],rtmap_to_subshare=list(self.subshare_routemap.keys())[0])
        self.step.genStep("Configure ECMP route on VR. Peer1")
        self.ConfigVR(self.ecmp_route_peer1,VR=self.vrs[self.sp2_vr_ix])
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
        self.step.genStep("Configure ECMP route on VR. Peer2")
        self.ConfigVR(self.ecmp_route_peer2,VR=self.vrs[self.sp2_vr2_ix])
        self.step.genStep("Configure BGP on VR. Peer2")
        self.ConfigVR(self.bgp_config_sp2_vr2,VR=self.vrs[self.sp2_vr2_ix])
        self.show_vr_config(self.vrs[self.sp2_vr2_ix])
        self.step.genStep("Validate BGP status. Peer2")
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_sp2_2[3]],appliance=self.spsessions[self.bgp_sp2_2_ix],retry=20))
        self.step.genStep("Verify appliance BGP route table for ECMP entries")
        assert_true(self.verify_bgp_route_table(self.spsessions[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'ECMP': 'Yes', 'Next_Hop_Addr':self.bgp_ecmp_route[2]['peer1Nh']}))
        assert_true(self.verify_bgp_route_table(self.spsessions[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'ECMP': 'Yes', 'Next_Hop_Addr':self.bgp_ecmp_route[2]['peer2Nh']}))
        self.step.genStep("Verify appliance learns same network from 2 BGP peer and install it on subnet table")
        assert_true(self.verify_routes(self.sps[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'learned_bgp': 'True', 'state': 'UP', 'nextHop' : self.tb_params[self.bgp_sp2[3]]}))
        assert_true(self.verify_routes(self.sps[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'learned_bgp': 'True', 'state': 'UP', 'nextHop' : self.tb_params[self.bgp_sp2_2[3]]}))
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
        assert_true(self.verify_routes(self.sps[self.bgp_sp_ix],self.bgp_ecmp_nw,**{'learned_bgp': 'True', 'state': 'UP', 'metric' : 100}))
        self.step.genStep("Send traffic through SDWAN fabric to test flow routing")
        #self.resetFlows()
        time.sleep(50)
        self.sendallTraffic(src=self.tg_names[0],dst_ip=self.ecmp_dest[3],dst_type=None)
        r1=self.iperf_traffic(self.tgs[0],self.tgs[1],port=5001,dst_ip=self.ecmp_dest[0],client_para=['-t','70','-b','0.01m'],server_para=['-t','90'], clear_process=self.tgs[0:2])
        r2=self.iperf_traffic(self.tgs[0],self.tgs[2],port=5002,dst_ip=self.ecmp_dest[1],client_para=['-t','70','-b','0.01m'],server_para=['-t','90'],clear_process=[self.tgs[2]])
        r3=self.iperf_traffic(self.tgs[0],self.tgs[3],port=5003,dst_ip=self.ecmp_dest[2],client_para=['-t','70','-b','0.01m'],server_para=['-t','90'],clear_process=[self.tgs[3]])
        time.sleep(30)
        flows=[{'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [5001], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[0]}, {'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [5002], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[1]},{'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [5003], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[2]},{'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [0], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[3]}]
        r=self.validate_loadbalance(flows,{'LAN routing':[self.ecmp_path[0],self.ecmp_path[1]]})
        self.abortTraffic(only_source=True)
        assert_true(True if r['LAN routing'][self.ecmp_path[0]] >= 0 and r['LAN routing'][self.ecmp_path[1]] >= 0 else False, 'Appliance is not load balancing flow')
        assert_true(self.validate_iperf_traffic(self.tgs[0],self.tgs[1],r1,dst_ip=self.ecmp_dest[0]))
        assert_true(self.validate_iperf_traffic(self.tgs[0],self.tgs[2],r2,dst_ip=self.ecmp_dest[1],port=5002))
        assert_true(self.validate_iperf_traffic(self.tgs[0],self.tgs[3],r3,dst_ip=self.ecmp_dest[2],port=5003))

        self.step.genStep("Admindown BGP peer2")
        self.bgp_config_sp2_neigh2.update({'enable': 'false'})
        self.ConfigBGPNeighbour(self.sps[self.bgp_sp2_2_ix],**self.bgp_config_sp2_neigh2)
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_sp2_2[3]],self.spsessions[self.bgp_sp2_2_ix],'Admin Down',10))
        time.sleep(15)
        self.step.genStep("Verify appliance BGP route table for ECMP entries")
        assert_true(self.verify_bgp_route_table(self.spsessions[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'ECMP': 'No', 'Best' : 'Yes*' , 'Next_Hop_Addr':self.bgp_ecmp_route[2]['peer1Nh']}))
        assert_false(self.verify_bgp_route_table(self.spsessions[self.bgp_sp2_ix],self.bgp_ecmp_nw,2,2,**{'ECMP': 'Yes', 'Next_Hop_Addr':self.bgp_ecmp_route[2]['peer2Nh']}))
        self.step.genStep("Verify appliance BGP route table after admin down BGP peer2")
        assert_true(self.verify_routes(self.sps[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'learned_bgp': 'True', 'state': 'UP', 'nextHop' : self.tb_params[self.bgp_sp2[3]]}))
        assert_false(self.verify_routes(self.sps[self.bgp_sp2_ix],self.bgp_ecmp_nw,1,1,**{'learned_bgp': 'True', 'state': 'UP', 'nextHop' : self.tb_params[self.bgp_sp2_2[3]]}))
        self.step.genStep("Verify appliance learns routes from BGP peer1")
        assert_true(self.verify_routes(self.sps[self.bgp_sp2_ix],self.sp2_peerVR_connctd_nw,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.bgp_sp2_ix],self.sp2_2_peerVR_connctd_nw,1,1))
        self.step.genStep("Verify appliance redistribute its local routes to BGP peer1")
        assert_true(self.verify_VR_routes(self.vrs[self.sp2_vr_ix],self.sp2_local_lan))
        assert_true(self.verify_VR_routes(self.vrs[self.sp2_vr_ix],self.sp2_local_wan))
        self.step.genStep("Verify appliance redistribute its sdwan learned routes to BGP peer1")
        assert_true(self.verify_VR_routes(self.vrs[self.sp2_vr_ix],self.sp1_local_wan))
        assert_true(self.verify_VR_routes(self.vrs[self.sp2_vr_ix],self.sp1_local_lan))
        self.step.genStep("Verify appliance subnet shares routes learned through BGP")
        assert_true(self.verify_routes(self.sps[self.bgp_sp_ix],self.bgp_ecmp_nw,**{'learned_bgp': 'True', 'state': 'UP', 'metric' : 100}))
        self.step.genStep("Send traffic through SDWAN fabric to test flow routing")
        self.resetFlows()
        time.sleep(50)
        self.sendallTraffic(src=self.tg_names[0],dst_ip=self.ecmp_dest[3],dst_type=None)
        r1=self.iperf_traffic(self.tgs[0],self.tgs[1],port=5001,dst_ip=self.ecmp_dest[0],client_para=['-t','70','-b','0.01m'],server_para=['-t','90'], clear_process=self.tgs[0:2])
        r2=self.iperf_traffic(self.tgs[0],self.tgs[2],port=5002,dst_ip=self.ecmp_dest[1],client_para=['-t','70','-b','0.01m'],server_para=['-t','90'],clear_process=[self.tgs[2]])
        r3=self.iperf_traffic(self.tgs[0],self.tgs[3],port=5003,dst_ip=self.ecmp_dest[2],client_para=['-t','70','-b','0.01m'],server_para=['-t','90'],clear_process=[self.tgs[3]])
        time.sleep(30)
        flows=[{'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [5001], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[0]}, {'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [5002], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[1]},{'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [5003], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[2]},{'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [0], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[3]}]
        r=self.validate_loadbalance(flows,{'LAN routing':[self.ecmp_path[0],self.ecmp_path[1]]})
        self.abortTraffic(only_source=True)
        assert_true(True if r['LAN routing'][self.ecmp_path[0]] == 4 and r['LAN routing'][self.ecmp_path[1]] == 0 else False, 'Appliance is not load balancing flow')
        assert_true(self.validate_iperf_traffic(self.tgs[0],self.tgs[1],r1,dst_ip=self.ecmp_dest[0]))
        assert_true(self.validate_iperf_traffic(self.tgs[0],self.tgs[2],r2,dst_ip=self.ecmp_dest[1],port=5002))
        assert_true(self.validate_iperf_traffic(self.tgs[0],self.tgs[3],r3,dst_ip=self.ecmp_dest[2],port=5003))

        self.step.genStep("Adminup BGP peer2")
        self.bgp_config_sp2_neigh2.update({'enable': 'true'})
        self.ConfigBGPNeighbour(self.sps[self.bgp_sp2_2_ix],**self.bgp_config_sp2_neigh2)
        self.step.genStep("Validate BGP status. Peer2")
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_sp2_2[3]],appliance=self.spsessions[self.bgp_sp2_2_ix],retry=20))
        self.step.genStep("Verify appliance BGP route table for ECMP entries")
        assert_true(self.verify_bgp_route_table(self.spsessions[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'ECMP': 'Yes', 'Next_Hop_Addr':self.bgp_ecmp_route[2]['peer1Nh']}))
        assert_true(self.verify_bgp_route_table(self.spsessions[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'ECMP': 'Yes', 'Next_Hop_Addr':self.bgp_ecmp_route[2]['peer2Nh']}))
        self.step.genStep("Verify appliance learns same network from 2 BGP peer and install it on subnet table")
        assert_true(self.verify_routes(self.sps[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'learned_bgp': 'True', 'state': 'UP', 'nextHop' : self.tb_params[self.bgp_sp2[3]]}))
        assert_true(self.verify_routes(self.sps[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'learned_bgp': 'True', 'state': 'UP', 'nextHop' : self.tb_params[self.bgp_sp2_2[3]]}))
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
        assert_true(self.verify_routes(self.sps[self.bgp_sp_ix],self.bgp_ecmp_nw,**{'learned_bgp': 'True', 'state': 'UP', 'metric' : 100}))
        self.step.genStep("Send traffic through SDWAN fabric to test flow routing")
        self.resetFlows()
        time.sleep(90)
        self.sendallTraffic(src=self.tg_names[0],dst_ip=self.ecmp_dest[3],dst_type=None)
        r1=self.iperf_traffic(self.tgs[0],self.tgs[1],port=5001,dst_ip=self.ecmp_dest[0],client_para=['-t','70','-b','0.01m'],server_para=['-t','90'], clear_process=self.tgs[0:2])
        r2=self.iperf_traffic(self.tgs[0],self.tgs[2],port=5002,dst_ip=self.ecmp_dest[1],client_para=['-t','70','-b','0.01m'],server_para=['-t','90'],clear_process=[self.tgs[2]])
        r3=self.iperf_traffic(self.tgs[0],self.tgs[3],port=5003,dst_ip=self.ecmp_dest[2],client_para=['-t','70','-b','0.01m'],server_para=['-t','90'],clear_process=[self.tgs[3]])
        time.sleep(30)
        flows=[{'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [5001], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[0]}, {'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [5002], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[1]},{'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [5003], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[2]},{'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [0], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[3]}]
        r=self.validate_loadbalance(flows,{'LAN routing':[self.ecmp_path[0],self.ecmp_path[1]]})
        self.abortTraffic(only_source=True)
        assert_true(True if r['LAN routing'][self.ecmp_path[0]] >= 0 and r['LAN routing'][self.ecmp_path[1]] >= 0 else False, 'Appliance is not load balancing flow')
        assert_true(self.validate_iperf_traffic(self.tgs[0],self.tgs[1],r1,dst_ip=self.ecmp_dest[0]))
        assert_true(self.validate_iperf_traffic(self.tgs[0],self.tgs[2],r2,dst_ip=self.ecmp_dest[1],port=5002))
        assert_true(self.validate_iperf_traffic(self.tgs[0],self.tgs[3],r3,dst_ip=self.ecmp_dest[2],port=5003))

        self.step.genStep("Disable BGP")
        self.bgp_config_sp2.update({'enable': 'false'})
        self.configbgp(self.sps[self.bgp_sp2_ix],**self.bgp_config_sp2)
        time.sleep(10)
        self.step.genStep("Enable BGP")
        self.bgp_config_sp2.update({'enable': 'true'})
        self.configbgp(self.sps[self.bgp_sp2_ix],**self.bgp_config_sp2)
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_sp2[3]],appliance=self.spsessions[self.bgp_sp2_ix],retry=20))
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_sp2_2[3]],appliance=self.spsessions[self.bgp_sp2_2_ix],retry=20))
        self.step.genStep("Verify appliance BGP route table for ECMP entries")
        assert_true(self.verify_bgp_route_table(self.spsessions[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'ECMP': 'Yes', 'Next_Hop_Addr':self.bgp_ecmp_route[2]['peer1Nh']}))
        assert_true(self.verify_bgp_route_table(self.spsessions[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'ECMP': 'Yes', 'Next_Hop_Addr':self.bgp_ecmp_route[2]['peer2Nh']}))
        self.step.genStep("Verify appliance learns same network from 2 BGP peer and install it on subnet table")
        assert_true(self.verify_routes(self.sps[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'learned_bgp': 'True', 'state': 'UP', 'nextHop' : self.tb_params[self.bgp_sp2[3]]}))
        assert_true(self.verify_routes(self.sps[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'learned_bgp': 'True', 'state': 'UP', 'nextHop' : self.tb_params[self.bgp_sp2_2[3]]}))
        self.step.genStep("Verify appliance subnet shares routes learned through BGP")
        assert_true(self.verify_routes(self.sps[self.bgp_sp_ix],self.bgp_ecmp_nw,**{'learned_bgp': 'True', 'state': 'UP', 'metric' : 100}))
        self.step.genStep("Send traffic through SDWAN fabric to test flow routing")
        self.resetFlows()
        time.sleep(60)
        self.sendallTraffic(src=self.tg_names[0],dst_ip=self.ecmp_dest[3],dst_type=None)
        r1=self.iperf_traffic(self.tgs[0],self.tgs[1],port=5001,dst_ip=self.ecmp_dest[0],client_para=['-t','70','-b','0.01m'],server_para=['-t','90'], clear_process=self.tgs[0:2])
        r2=self.iperf_traffic(self.tgs[0],self.tgs[2],port=5002,dst_ip=self.ecmp_dest[1],client_para=['-t','70','-b','0.01m'],server_para=['-t','90'],clear_process=[self.tgs[2]])
        r3=self.iperf_traffic(self.tgs[0],self.tgs[3],port=5003,dst_ip=self.ecmp_dest[2],client_para=['-t','70','-b','0.01m'],server_para=['-t','90'],clear_process=[self.tgs[3]])
        time.sleep(30)
        flows=[{'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [5001], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[0]}, {'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [5002], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[1]},{'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [5003], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[2]},{'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [0], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[3]}]
        r=self.validate_loadbalance(flows,{'LAN routing':[self.ecmp_path[0],self.ecmp_path[1]]})
        assert_true(True if r['LAN routing'][self.ecmp_path[0]] >= 0 and r['LAN routing'][self.ecmp_path[1]] >= 0 else False, 'Appliance is not load balancing flow')
        assert_true(self.validate_iperf_traffic(self.tgs[0],self.tgs[1],r1,dst_ip=self.ecmp_dest[0]))
        assert_true(self.validate_iperf_traffic(self.tgs[0],self.tgs[2],r2,dst_ip=self.ecmp_dest[1],port=5002))
        assert_true(self.validate_iperf_traffic(self.tgs[0],self.tgs[3],r3,dst_ip=self.ecmp_dest[2],port=5003))

        self.step.genStep("Configure Appliance to Peer2 iBGP path attribute local prefernce to 60 and test ECMP selection")
        self.bgp_config_sp2_vr2=['router bgp 100', ' bgp log-neighbor-changes', 'redistribute connected', 'redistribute static', 'neighbor {} remote-as 100'.format(self.tb_params[self.bgp_sp2_2[2]]), 'neighbor {} route-map match_ecmp out'.format(self.tb_params[self.bgp_sp2_2[2]]), 'end']
        self.ConfigVR(self.access_list_cnfg1,VR=self.vrs[self.sp2_vr2_ix])
        self.ConfigVR(self.access_list_cnfg2,VR=self.vrs[self.sp2_vr2_ix])
        self.ConfigVR(self.routemap_config_sp2_vr2,VR=self.vrs[self.sp2_vr2_ix])
        self.ConfigVR(self.bgp_config_sp2_vr2,VR=self.vrs[self.sp2_vr2_ix])
        self.vrs[self.sp2_vr2_ix]['vr_sess'].execute('clear bgp all 100')
        #newly added on 12 jul 2023
        self.step.genStep("Removing default local prefreance 100 on ecvb added by jkumar")
        self.bgp_in_maps_orig = applianceGetBySp(RestURL.ROUTE_REDIST_MAP_BGP_IN, self.sps[self.bgp_sp2_ix])
        default_map = self.bgp_in_maps_orig
        default_map['default_rtmap_bgp_inbound_br']['prio']['65535']['set']={'action':'permit'}
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_BGP_IN,default_map, self.sps[self.bgp_sp2_ix])
        time.sleep(6)
        self.step.genStep("Validate BGP status. Peer2")
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_sp2_2[3]],appliance=self.spsessions[self.bgp_sp2_2_ix],retry=20))
        self.step.genStep("Wait for 30 sec for route update")
        time.sleep(30)
        self.step.genStep("Verify appliance BGP route table for ECMP entries")
        assert_true(self.verify_bgp_route_table(self.spsessions[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'ECMP': 'No', 'Next_Hop_Addr':self.bgp_ecmp_route[2]['peer1Nh']}))
        assert_true(self.verify_bgp_route_table(self.spsessions[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'ECMP': 'No', 'Next_Hop_Addr':self.bgp_ecmp_route[2]['peer2Nh']}))
        assert_true(self.verify_routes(self.sps[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'learned_bgp': 'True', 'state': 'UP', 'nextHop' : self.tb_params[self.bgp_sp2[3]]}))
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
        assert_true(self.verify_routes(self.sps[self.bgp_sp_ix],self.bgp_ecmp_nw,**{'learned_bgp': 'True', 'state': 'UP', 'metric' : 100}))
        assert_true(self.verify_routes(self.sps[self.bgp_sp_ix],self.sp2_peerVR_connctd_nw,**{'learned_bgp': 'True', 'state': 'UP', 'metric' : 100}))
        assert_true(self.verify_routes(self.sps[self.bgp_sp_ix],self.sp2_2_peerVR_connctd_nw,**{'learned_bgp': 'True', 'state': 'UP', 'metric' : 100}))

    def after(self):
        try:
            self.step.genStep("Clear configuration")
            self.tgs[0]['tgsess'].execute('killall ping')
            self.abortTraffic()
            self.step.genStep("Set default routemap")
            self.ConfigSubnetshare(self.sps[self.bgp_sp2_ix])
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
            appliancePostBySp(RestURL.ROUTE_REDIST_MAP_BGP_IN, self.bgp_in_maps_orig, self.sps[self.bgp_sp2_ix])

