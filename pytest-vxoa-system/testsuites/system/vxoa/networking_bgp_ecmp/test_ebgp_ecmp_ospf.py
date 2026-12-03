import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress


pytestmark = [
    pytest.mark.systemtest_ebgp_ecmp_ospf,
    pytest.mark.bgp_ecmp_ospf,
    pytest.mark.bgp_ecmp
]
class test_ebgp_ecmp_ospf(SystemVxoaBGPCFD, TestCase):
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
        self.bgp_config_sp2_vr2=['router bgp 1700', ' bgp log-neighbor-changes', 'redistribute connected', 'redistribute static', 'neighbor {} remote-as 650'.format(self.tb_params[self.bgp_sp2_2[2]]), 'exit', 'exit']
        #OSPF Config
        self.ospf_remote=self.drive_data['OSPF_Remote']
        self.sp_ix_ospf=int(self.ospf_remote[0])
        self.vr_ix_ospf=int(self.ospf_remote[1])
        self.ospf_config_sp={'router_id': (lab_credentials.get('ip_0013')), 'adv_ospf_to_sp': 'enable', 'interfaces': [[self.ospf_remote[2], ('0.0.0.0'), 1, 1, 'enable', 10, 20, 1, 4, ['None'], '']], 'adv_bgp_to_ospf': ['', 2, 60, 8860], 'adv_sp_to_ospf': ['enable', 2, 61, 8861], 'adv_local_to_ospf': ['enable', 2, 62, 8862], 'ospf': 'enable'}
        a=self.ospf_remote[3:5]
        self.ospf_network=str(ipaddress.ip_network(str(self.tb_params[a[0]]+'/'+a[1]),strict=False).network_address)
        self.ospf_config_vr=['router ospf 1', ('router-id ' + lab_credentials.get('ip_0120')), 'redistribute static subnets', 'redistribute connected subnets', 'network {} {} area 0'.format(self.ospf_network,a[1])]
        self.bgp_ecmp_route=self.drive_data['ecmp_route']
        self.ecmp_dest=self.drive_data['ecmp_dest']
        self.ecmp_path=self.drive_data['ecmp_path']
        self.bgp_ecmp_route=self.drive_data['ecmp_route']
        if not isinstance(self.bgp_ecmp_route[2], dict):
            a=json.loads(self.bgp_ecmp_route[2].replace("'", "\""))
            a['peer1Nh']=self.tb_params[a['peer1Nh']]
            a['peer2Nh']=self.tb_params[a['peer2Nh']]
            a['ospfNh']=self.tb_params[a['ospfNh']]
            self.bgp_ecmp_route[2]=a
        self.ecmp_route_peer1=['ip route  {1} {2} {0}'.format(self.bgp_ecmp_route[2]['peer1Nh'],*self.bgp_ecmp_route), 'exit']
        self.ecmp_route_peer2=['ip route  {1} {2} {0}'.format(self.bgp_ecmp_route[2]['peer2Nh'],*self.bgp_ecmp_route), 'exit']
        self.ecmp_route_ospfpeer=['ip route  {1} {2} {0}'.format(self.bgp_ecmp_route[2]['ospfNh'],*self.bgp_ecmp_route), 'exit']
        b=self.drive_data['Bgp_sp2_local_lan']
        c=self.drive_data['Bgp_sp2_local_wan']
        d=self.drive_data['Bgp_sp1_local_wan']
        e=self.drive_data['Bgp_sp2_peerVR']
        f=self.drive_data['Bgp_sp2_2_peerVR']
        g=self.drive_data['Bgp_sp1_local_lan']
        h=self.drive_data['OSPF_peerVR']
        self.sp2_local_lan=str(ipaddress.ip_network(str(self.tb_params[b[0]]+'/'+b[1]),strict=False))
        self.sp2_local_wan=str(ipaddress.ip_network(str(self.tb_params[c[0]]+'/'+c[1]),strict=False))
        self.sp1_local_wan=str(ipaddress.ip_network(str(self.tb_params[d[0]]+'/'+d[1]),strict=False))
        self.bgp_ecmp_nw=str(ipaddress.ip_network(str(self.bgp_ecmp_route[0]+'/'+self.bgp_ecmp_route[1]),strict=False))
        self.sp2_peerVR_connctd_nw=str(ipaddress.ip_network(str(self.tb_params[e[0]]+'/'+e[1]),strict=False))
        self.sp2_2_peerVR_connctd_nw=str(ipaddress.ip_network(str(self.tb_params[f[0]]+'/'+f[1]),strict=False))
        self.sp1_local_lan=str(ipaddress.ip_network(str(self.tb_params[g[0]]+'/'+g[1]),strict=False))
        self.sp2_ospf_peerVR_connctd_nw=str(ipaddress.ip_network(str(self.tb_params[h[0]]+'/'+h[1]),strict=False))

    def test_ebgp_ecmp_ospf(self):
        self.step.genStep("Kill all ping process in tg")
        self.tgs[0]['tgsess'].execute('killall ping')
        self.step.genStep("Clear OSPF configuration on VR")
        self.clear_ospf(self.vrs[self.vr_ix_ospf])
        self.step.genStep("Configure ospf on VR")
        self.ConfigVR(self.ospf_config_vr,VR=self.vrs[self.vr_ix_ospf])
        self.step.genStep("Configure ospf on appliance:SP2")
        self.BGPCli.configOSPF(self.sp_ix_ospf,self.spsessions[self.sp_ix_ospf],self.ospf_config_sp)
        self.step.genStep("Configure ECMP route on ospf peer")
        self.ConfigVR(self.ecmp_route_ospfpeer,VR=self.vrs[self.vr_ix_ospf])
        self.step.genStep("Clear BGP configuration on VR")
        self.clear_bgp(VR=self.vrs[self.sp2_vr_ix])
        self.clear_bgp(VR=self.vrs[self.sp2_vr2_ix])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DisableBGP(self.sps[self.bgp_sp_ix])
        self.DisableBGP(self.sps[self.bgp_sp2_ix])
        self.DeleteBGPNeighbor(self.sps[self.bgp_sp_ix],'')
        self.DeleteBGPNeighbor(self.sps[self.bgp_sp2_ix],'')
        self.step.genStep("Clear OSPF configuration on VR")
        self.clear_ospf(self.vrs[self.vr_ix_ospf])
        self.step.genStep("Configure ECMP route on ospf peer")
        self.ConfigVR(self.ecmp_route_ospfpeer,VR=self.vrs[self.vr_ix_ospf])
        self.step.genStep("Configure ECMP route on VR. Peer1")
        self.ConfigVR(self.ecmp_route_peer1,VR=self.vrs[self.sp2_vr_ix])
        self.step.genStep("Configure ECMP route on VR. Peer2")
        self.ConfigVR(self.ecmp_route_peer2,VR=self.vrs[self.sp2_vr2_ix])
        self.step.genStep("Configure ospf on VR")
        self.ConfigVR(self.ospf_config_vr,VR=self.vrs[self.vr_ix_ospf])
        self.step.genStep("Configure ospf on appliance:SP2")
        self.BGPCli.configOSPF(self.sp_ix_ospf,self.spsessions[self.sp_ix_ospf],self.ospf_config_sp)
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
        self.step.genStep("Configure BGP on VR. ")
        self.ConfigVR(self.bgp_config_sp2_vr2,VR=self.vrs[self.sp2_vr2_ix])
        self.show_vr_config(self.vrs[self.sp2_vr2_ix])
        self.step.genStep("Validate BGP status. Peer2")
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_sp2_2[3]],appliance=self.spsessions[self.bgp_sp2_2_ix],retry=20))
        self.step.genStep("Enable ECMP")
        self.ConfigEcmp(self.sps[self.bgp_sp2_ix])
        self.step.genStep("Verify appliance BGP route table for ECMP entries")
        assert_true(self.verify_bgp_route_table(self.spsessions[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'ECMP': 'Yes', 'Next_Hop_Addr':self.tb_params[self.bgp_sp2[3]]}))
        assert_true(self.verify_bgp_route_table(self.spsessions[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'ECMP': 'Yes', 'Next_Hop_Addr':self.tb_params[self.bgp_sp2_2[3]]}))
        self.step.genStep("Verify appliance learns same network from 2 BGP peer and install it on subnet table")
        assert_true(self.verify_routes(self.sps[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'learned_bgp': 'True', 'state': 'UP', 'nextHop' : self.tb_params[self.bgp_sp2[3]]}))
        assert_true(self.verify_routes(self.sps[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'learned_bgp': 'True', 'state': 'UP', 'nextHop' : self.tb_params[self.bgp_sp2_2[3]]}))
        self.step.genStep("Verify appliance learns routes from OSPF peer")
        assert_true(self.verify_routes(self.sps[self.sp_ix_ospf],self.bgp_ecmp_nw,**{'learned_ospf': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_ospf],self.sp2_ospf_peerVR_connctd_nw,**{'learned_ospf': 'True', 'state': 'UP'}))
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
        assert_false(self.verify_routes(self.sps[self.bgp_sp_ix],self.bgp_ecmp_nw,1,1,**{'learned_ospf': 'True'}))
        self.step.genStep("Verify appliance load balance traffic between BGP identical route path")
        self.resetFlows()
        time.sleep(5)
        self.sendallTraffic(src=self.tg_names[0],dst_ip=self.ecmp_dest[3],dst_type=None)
        r1=self.iperf_traffic(self.tgs[0],self.tgs[1],port=5001,dst_ip=self.ecmp_dest[0],client_para=['-t','70','-b','0.01m'],server_para=['-t','90'], clear_process=self.tgs[0:2])
        r2=self.iperf_traffic(self.tgs[0],self.tgs[2],port=5002,dst_ip=self.ecmp_dest[1],client_para=['-t','70','-b','0.01m'],server_para=['-t','90'],clear_process=[self.tgs[2]])
        r3=self.iperf_traffic(self.tgs[0],self.tgs[3],port=5003,dst_ip=self.ecmp_dest[2],client_para=['-t','70','-b','0.01m'],server_para=['-t','90'],clear_process=[self.tgs[3]])
        time.sleep(30)
        flows=[{'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [5001], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[0]}, {'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [5002], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[1]},{'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [5003], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[2]},{'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [0], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[3]}]
        r=self.validate_loadbalance(flows,{'LAN routing':[self.ecmp_path[0],self.ecmp_path[1],self.ecmp_path[2]]})
        self.abortTraffic(only_source=True)
        assert_true(True if r['LAN routing'][self.ecmp_path[0]] >= 0 and r['LAN routing'][self.ecmp_path[1]] >= 0 and r['LAN routing'][self.ecmp_path[2]] == 0 else False, 'Appliance is not load balancing flow')
        assert_true(self.validate_iperf_traffic(self.tgs[0],self.tgs[1],r1,dst_ip=self.ecmp_dest[0]))
        assert_true(self.validate_iperf_traffic(self.tgs[0],self.tgs[2],r2,dst_ip=self.ecmp_dest[1],port=5002))
        assert_true(self.validate_iperf_traffic(self.tgs[0],self.tgs[3],r3,dst_ip=self.ecmp_dest[2],port=5003))

        self.step.genStep("Disable BGP")
        self.bgp_config_sp2.update({'enable': 'false'})
        self.configbgp(self.sps[self.bgp_sp2_ix],**self.bgp_config_sp2)
        time.sleep(10)
        self.step.genStep("Verify Appliance remove BGP learned route after disabling BGP")
        assert_false(self.verify_routes(self.sps[self.bgp_sp2_ix],self.bgp_ecmp_nw,1,1,**{'learned_bgp': 'True', 'state': 'UP', 'nextHop' : self.tb_params[self.bgp_sp2[3]]}))
        assert_false(self.verify_routes(self.sps[self.bgp_sp2_ix],self.bgp_ecmp_nw,1,1,**{'learned_bgp': 'True', 'state': 'UP', 'nextHop' : self.tb_params[self.bgp_sp2_2[3]]}))
        self.step.genStep("Verify appliance learns routes from OSPF peer")
        assert_true(self.verify_routes(self.sps[self.sp_ix_ospf],self.bgp_ecmp_nw,**{'learned_ospf': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_ospf],self.sp2_ospf_peerVR_connctd_nw,**{'learned_ospf': 'True', 'state': 'UP'}))
        self.step.genStep("Verify appliance learns routes from BGP peer")
        assert_false(self.verify_routes(self.sps[self.bgp_sp2_ix],self.sp2_peerVR_connctd_nw,1,1))
        assert_false(self.verify_routes(self.sps[self.bgp_sp2_ix],self.sp2_2_peerVR_connctd_nw,1,1))
        self.step.genStep("Verify appliance subnet shares routes learned through OSPF")
        assert_true(self.verify_routes(self.sps[self.bgp_sp_ix],self.bgp_ecmp_nw,**{'learned_ospf': 'True', 'state': 'UP'}))
        self.step.genStep("Verify appliance forward traffic over path learned by OSPF.")
        self.resetFlows()
        time.sleep(50)
        self.sendallTraffic(src=self.tg_names[0],dst_ip=self.ecmp_dest[3],dst_type=None)
        r1=self.iperf_traffic(self.tgs[0],self.tgs[1],port=5001,dst_ip=self.ecmp_dest[0],client_para=['-t','70','-b','0.01m'],server_para=['-t','90'], clear_process=self.tgs[0:2])
        r2=self.iperf_traffic(self.tgs[0],self.tgs[2],port=5002,dst_ip=self.ecmp_dest[1],client_para=['-t','70','-b','0.01m'],server_para=['-t','90'],clear_process=[self.tgs[2]])
        r3=self.iperf_traffic(self.tgs[0],self.tgs[3],port=5003,dst_ip=self.ecmp_dest[2],client_para=['-t','70','-b','0.01m'],server_para=['-t','90'],clear_process=[self.tgs[3]])
        time.sleep(30)
        flows=[{'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [5001], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[0]}, {'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [5002], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[1]},{'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [5003], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[2]},{'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [0], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[3]}]
        r=self.validate_loadbalance(flows,{'LAN routing':[self.ecmp_path[0],self.ecmp_path[1],self.ecmp_path[2]]})
        self.abortTraffic(only_source=True)
        assert_true(True if r['LAN routing'][self.ecmp_path[0]] == 0 and r['LAN routing'][self.ecmp_path[1]] == 0 and  r['LAN routing'][self.ecmp_path[2]] == 4 else False, 'Appliance is not forwarding all traffic through path learned by OSPF')
        assert_true(self.validate_iperf_traffic(self.tgs[0],self.tgs[1],r1,dst_ip=self.ecmp_dest[0]))
        assert_true(self.validate_iperf_traffic(self.tgs[0],self.tgs[2],r2,dst_ip=self.ecmp_dest[1],port=5002))
        assert_true(self.validate_iperf_traffic(self.tgs[0],self.tgs[3],r3,dst_ip=self.ecmp_dest[2],port=5003))

        self.step.genStep("Enable BGP")
        self.bgp_config_sp2.update({'enable': 'true'})
        self.configbgp(self.sps[self.bgp_sp2_ix],**self.bgp_config_sp2)
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_sp2[3]],appliance=self.spsessions[self.bgp_sp2_ix],retry=20))
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_sp2_2[3]],appliance=self.spsessions[self.bgp_sp2_2_ix],retry=20))
        self.step.genStep("Verify appliance BGP route table for ECMP entries")
        assert_true(self.verify_bgp_route_table(self.spsessions[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'ECMP': 'Yes', 'Next_Hop_Addr':self.tb_params[self.bgp_sp2[3]]}))
        assert_true(self.verify_bgp_route_table(self.spsessions[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'ECMP': 'Yes', 'Next_Hop_Addr':self.tb_params[self.bgp_sp2_2[3]]}))
        self.step.genStep("Verify appliance learns same network from 2 BGP peer and install it on subnet table")
        assert_true(self.verify_routes(self.sps[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'learned_bgp': 'True', 'state': 'UP', 'nextHop' : self.tb_params[self.bgp_sp2[3]]}))
        assert_true(self.verify_routes(self.sps[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'learned_bgp': 'True', 'state': 'UP', 'nextHop' : self.tb_params[self.bgp_sp2_2[3]]}))
        self.step.genStep("Verify appliance learns routes from OSPF peer")
        assert_true(self.verify_routes(self.sps[self.sp_ix_ospf],self.bgp_ecmp_nw,**{'learned_ospf': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_ospf],self.sp2_ospf_peerVR_connctd_nw,**{'learned_ospf': 'True', 'state': 'UP'}))

        self.step.genStep("Admindown BGP peer2")
        self.bgp_config_sp2_neigh2.update({'enable': 'false'})
        self.ConfigBGPNeighbour(self.sps[self.bgp_sp2_2_ix],**self.bgp_config_sp2_neigh2)
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_sp2_2[3]],self.spsessions[self.bgp_sp2_2_ix],'Admin Down',10))
        time.sleep(6)
        self.step.genStep("Verify appliance BGP route table for ECMP entries")
        assert_true(self.verify_bgp_route_table(self.spsessions[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'ECMP': 'No', 'Next_Hop_Addr':self.tb_params[self.bgp_sp2[3]]}))
        assert_false(self.verify_bgp_route_table(self.spsessions[self.bgp_sp2_ix],self.bgp_ecmp_nw,1,1,**{'Next_Hop_Addr':self.tb_params[self.bgp_sp2_2[3]]}))
        self.step.genStep("Verify appliance BGP route table after admin down BGP peer2")
        assert_true(self.verify_routes(self.sps[self.bgp_sp2_ix],self.bgp_ecmp_nw,**{'learned_bgp': 'True', 'state': 'UP', 'nextHop' : self.tb_params[self.bgp_sp2[3]]}))
        assert_false(self.verify_routes(self.sps[self.bgp_sp2_ix],self.bgp_ecmp_nw,1,1,**{'learned_bgp': 'True', 'state': 'UP', 'nextHop' : self.tb_params[self.bgp_sp2_2[3]]}))
        self.step.genStep("Verify appliance learns routes from OSPF peer")
        assert_true(self.verify_routes(self.sps[self.sp_ix_ospf],self.bgp_ecmp_nw,**{'learned_ospf': 'True', 'state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.sp_ix_ospf],self.sp2_ospf_peerVR_connctd_nw,**{'learned_ospf': 'True', 'state': 'UP'}))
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
        assert_true(self.verify_routes(self.sps[self.bgp_sp_ix],self.bgp_ecmp_nw,**{'learned_bgp': 'True', 'state': 'UP'}))
        assert_false(self.verify_routes(self.sps[self.bgp_sp_ix],self.bgp_ecmp_nw,1,1,**{'learned_ospf': 'True'}))
        self.step.genStep("Verify appliance forward traffic through path learned by BGP(peer1) even if BGP peer2 is down")
        self.resetFlows()
        time.sleep(5)
        self.sendallTraffic(src=self.tg_names[0],dst_ip=self.ecmp_dest[3],dst_type=None)
        r1=self.iperf_traffic(self.tgs[0],self.tgs[1],port=5001,dst_ip=self.ecmp_dest[0],client_para=['-t','70','-b','0.01m'],server_para=['-t','90'], clear_process=self.tgs[0:2])
        r2=self.iperf_traffic(self.tgs[0],self.tgs[2],port=5002,dst_ip=self.ecmp_dest[1],client_para=['-t','70','-b','0.01m'],server_para=['-t','90'],clear_process=[self.tgs[2]])
        r3=self.iperf_traffic(self.tgs[0],self.tgs[3],port=5003,dst_ip=self.ecmp_dest[2],client_para=['-t','70','-b','0.01m'],server_para=['-t','90'],clear_process=[self.tgs[3]])
        time.sleep(20)
        flows=[{'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [5001], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[0]}, {'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [5002], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[1]},{'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [5003], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[2]},{'expected' : 1, 'loops' : 5, 'interval' : 6,'ports' : [0], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : self.ecmp_dest[3]}]
        r=self.validate_loadbalance(flows,{'LAN routing':[self.ecmp_path[0],self.ecmp_path[1],self.ecmp_path[2]]})
        self.abortTraffic(only_source=True)
        assert_true(True if r['LAN routing'][self.ecmp_path[0]] == 4 and r['LAN routing'][self.ecmp_path[1]] == 0 and r['LAN routing'][self.ecmp_path[2]] == 0 else False, 'Appliance is not forwarding traffic through path learned by BGP')
        assert_true(self.validate_iperf_traffic(self.tgs[0],self.tgs[1],r1,dst_ip=self.ecmp_dest[0]))
        assert_true(self.validate_iperf_traffic(self.tgs[0],self.tgs[2],r2,dst_ip=self.ecmp_dest[1],port=5002))
        assert_true(self.validate_iperf_traffic(self.tgs[0],self.tgs[3],r3,dst_ip=self.ecmp_dest[2],port=5003))

    def after(self):
        self.step.genStep("Clear configuration")
        self.tgs[0]['tgsess'].execute('killall ping')
        self.step.genStep("Disable ECMP")
        self.ConfigEcmp(self.sps[self.bgp_sp2_ix],'false')
        self.step.genStep("Remove OSPF interface on appliance:SP1")
        self.BGPCli.removeExistOSPFInterfaces(self.spsessions[self.sp_ix_ospf])
        self.step.genStep("Clear BGP configuration on VR")
        self.clear_bgp(VR=self.vrs[self.sp2_vr_ix])
        self.clear_bgp(VR=self.vrs[self.sp2_vr2_ix])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DisableBGP(self.sps[self.bgp_sp_ix])
        self.DisableBGP(self.sps[self.bgp_sp2_ix])
        self.DeleteBGPNeighbor(self.sps[self.bgp_sp_ix],'')
        self.DeleteBGPNeighbor(self.sps[self.bgp_sp2_ix],'')
        self.step.genStep("Remove OSPF interface on appliance:SP1")
        self.BGPCli.removeExistOSPFInterfaces(self.spsessions[self.sp_ix_ospf])
        self.step.genStep("Clear OSPF configuration on VR")
        self.clear_ospf(self.vrs[self.vr_ix_ospf])
