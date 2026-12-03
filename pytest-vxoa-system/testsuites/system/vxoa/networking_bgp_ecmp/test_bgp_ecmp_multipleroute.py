import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress


pytestmark = [
    pytest.mark.systemtest_bgp_ecmp_multipleroute,
    pytest.mark.bgp_ecmp
]
class test_bgp_ecmp_multipleroute(SystemVxoaBGPCFD, TestCase):
    '''
    Steps:
        #Configure iBGP session between SP2 and VR5 
        #Configure iBGP session between SP2 and VR6
        #Add ECMP route on both VR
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
        self.ecmp_multiple_route=self.drive_data['ecmp_multiple_route']
        self.ecmp_dest=self.drive_data['ecmp_dest']
        self.ecmp_path=self.drive_data['ecmp_path']
        self.bgp_ecmp_route=self.drive_data['ecmp_route']
        if not isinstance(self.bgp_ecmp_route[2], dict):
            a=json.loads(self.bgp_ecmp_route[2].replace("'", "\""))
            a['peer1Nh']=self.tb_params[a['peer1Nh']]
            a['peer2Nh']=self.tb_params[a['peer2Nh']]
            a['ospfNh']=self.tb_params[a['ospfNh']]
            self.bgp_ecmp_route[2]=a
        self.ecmp_multiple_route_nw=[x+'/24' for x in self.ecmp_multiple_route]
        self.ecmp_multiple_route_ip=[re.sub('\.[0-9]+$','.1',x) for x in self.ecmp_multiple_route]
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

    def test_bgp_ecmp_multipleroute(self):
        self.tgs[0]['tgsess'].execute('killall ping')
        self.step.genStep("Clear BGP configuration on VR")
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
        [self.ConfigVR(['ip route  {1} {2} {0}'.format(self.bgp_ecmp_route[2]['peer1Nh'],x,('255.255.255.0')), 'exit'],VR=self.vrs[self.sp2_vr_ix]) for x in self.ecmp_multiple_route]
        self.step.genStep("Configure ECMP route on VR. Peer2")
        [self.ConfigVR(['ip route  {1} {2} {0}'.format(self.bgp_ecmp_route[2]['peer2Nh'],x,('255.255.255.0')), 'exit'],VR=self.vrs[self.sp2_vr2_ix]) for x in self.ecmp_multiple_route]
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
        self.step.genStep("Configure BGP on VR. Peer2")
        self.ConfigVR(self.bgp_config_sp2_vr2,VR=self.vrs[self.sp2_vr2_ix])
        self.show_vr_config(self.vrs[self.sp2_vr2_ix])
        self.step.genStep("Validate BGP status. Peer2")
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_sp2_2[3]],appliance=self.spsessions[self.bgp_sp2_2_ix],retry=20))
        self.step.genStep("Enable ECMP")
        self.ConfigEcmp(self.sps[self.bgp_sp2_ix])
        self.step.genStep("Verify appliance BGP route table for ECMP entries")
        for r in self.ecmp_multiple_route_nw:
            assert_true(self.verify_bgp_route_table(self.spsessions[self.bgp_sp2_ix],r,**{'ECMP': 'Yes', 'Next_Hop_Addr':self.bgp_ecmp_route[2]['peer1Nh']}))
            assert_true(self.verify_bgp_route_table(self.spsessions[self.bgp_sp2_ix],r,**{'ECMP': 'Yes', 'Next_Hop_Addr':self.bgp_ecmp_route[2]['peer2Nh']}))
        self.step.genStep("Verify appliance learns same network from 2 BGP peer and install it on subnet table")
        for r in self.ecmp_multiple_route_nw:
            assert_true(self.verify_routes(self.sps[self.bgp_sp2_ix],r,**{'learned_bgp': 'True', 'state': 'UP', 'nextHop' : self.tb_params[self.bgp_sp2[3]]}))
            assert_true(self.verify_routes(self.sps[self.bgp_sp2_ix],r,**{'learned_bgp': 'True', 'state': 'UP', 'nextHop' : self.tb_params[self.bgp_sp2_2[3]]}))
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
        for r in self.ecmp_multiple_route_nw:
            assert_true(self.verify_routes(self.sps[self.bgp_sp_ix],r,**{'learned_bgp': 'True', 'state': 'UP', 'metric' : 100}))
        self.resetFlows()
        time.sleep(20)
        flows=[]
        # r1=[]
        r={'LAN routing': {self.ecmp_path[0]:0, self.ecmp_path[1]:0}}
        for ip in self.ecmp_multiple_route_ip:
            self.sendallTraffic(src=self.tg_names[0],dst_ip=ip,dst_type=None)
            time.sleep(15)
            p={'expected' : 1, 'loops' : 3, 'interval' : 6,'ports' : [0], 'sp' : self.sps[self.bgp_sp2_ix], 'src_ip' : self.tgs[0]['datapath_ip'], 'dst_ip' : ip}
            # flows.append(p)
            r1=self.validate_loadbalance([p], {'LAN routing': [self.ecmp_path[0], self.ecmp_path[1]]})
            if r1['LAN routing'][self.ecmp_path[0]] == 1:
                r['LAN routing'][self.ecmp_path[0]] +=1
            elif r1['LAN routing'][self.ecmp_path[1]] == 1:
                r['LAN routing'][self.ecmp_path[1]] +=1
        self.step.genStep("r:%s" % r)
        # r=self.validate_loadbalance(flows,{'LAN routing':[self.ecmp_path[0],self.ecmp_path[1]]})
        self.abortTraffic(only_source=True)
        assert_true(True if r['LAN routing'][self.ecmp_path[0]] >= 1 and r['LAN routing'][self.ecmp_path[1]] >= 1 else False, 'Appliance is not load balancing flow(not even with ratio 1:9)')

    def after(self):
        self.step.genStep("Clear configuration")
        self.tgs[0]['tgsess'].execute('killall ping')
        self.step.genStep("Set default routemap")
        self.ConfigSubnetshare(self.sps[self.bgp_sp2_ix])
        self.step.genStep("Remove ECMP route on VR. Peer1")
        [self.ConfigVR(['no ip route  {} {}'.format(x,('255.255.255.0')), 'exit'],VR=self.vrs[self.sp2_vr_ix]) for x in self.ecmp_multiple_route]
        self.step.genStep("Remove ECMP route on VR. Peer2")
        [self.ConfigVR(['no ip route  {} {}'.format(x,('255.255.255.0')), 'exit'],VR=self.vrs[self.sp2_vr2_ix]) for x in self.ecmp_multiple_route]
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
