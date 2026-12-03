import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress


pytestmark = [
    pytest.mark.systemtest_vxoa_55388,
    pytest.mark.bgp_cfd_nonvrf
]
class test_vxoa_55388(SystemVxoaBGPCFD, TestCase):
    '''
    VXOA-55388:BGP session fails when 0.0.0.0/32 prefix received

    author: vnatarajan
    '''
    def init(self):
        self.bgp_default=self.drive_data['Bgp_default']
        self.sp_ix_d=int(self.bgp_default[0])
        self.bgp_red=self.drive_data['Bgp_red']
        self.sp_ix_r=int(self.bgp_red[0])
        self.vr_ix_r=int(self.bgp_red[1])
        self.bgp_config_red={'asn':'100','rtr_id':(lab_credentials.get('ip_0013'))}
        self.bgp_config_red_neigh1={"remote_as": 200,'n_ip' : self.tb_params[self.bgp_red[3]],'type': 'PE-router', 'rtmap_inbound' : 'default_rtmap_bgp_inbound_pe', 'rtmap_outbound' : 'default_rtmap_bgp_outbound_pe'}
        self.bgp_config_red_vr=['router bgp 200', ' bgp log-neighbor-changes', 'redistribute connected', 'redistribute static', 'neighbor {} remote-as 100'.format(self.tb_params[self.bgp_red[2]]), 'exit', 'exit']
        a=self.drive_data['Bgp_red_learned_nw_appliance']
        b=self.drive_data['Bgp_red_learned_nw_vr']
        c=self.drive_data['Bgp_red_localwan']
        d=self.drive_data['Bgp_red_learned_subshnw_vr']
        self.sp2_peerVR_connctd_nw=str(ipaddress.ip_network(str(self.tb_params[a[0]]+'/'+a[1]),strict=False))
        self.sp2_local_lan=str(ipaddress.ip_network(str(self.tb_params[b[0]]+'/'+b[1]),strict=False))
        self.sp2_local_wan=str(ipaddress.ip_network(str(self.tb_params[c[0]]+'/'+c[1]),strict=False))
        self.sp1_local_lan=str(ipaddress.ip_network(str(self.tb_params[d[0]]+'/'+d[1]),strict=False))
        self.static_route=[('ip route 0.0.0.0 255.255.255.255 {}').format(self.tb_params[self.drive_data['Bgp_red_tg'][0]])]
        self.static_route_unconfig=[('no ip route 0.0.0.0 255.255.255.255')]

    def test_vxoa_55388(self):
        self.step.genStep("Clear BGP configuration on VR")
        self.clear_bgp(VR=self.vrs[self.vr_ix_r])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_r])
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'')
        self.step.genStep(("Configure static route to adverdise 0.0.0.0/32 network"))
        self.ConfigVR(self.static_route,VR=self.vrs[self.vr_ix_r])
        self.step.genStep("Configure BGP on Appliance. Peer1")
        self.configbgp(self.sps[self.sp_ix_r],**self.bgp_config_red)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_r],**self.bgp_config_red_neigh1)
        self.step.genStep("Configure BGP on VR. Peer1")
        self.ConfigVR(self.bgp_config_red_vr,VR=self.vrs[self.vr_ix_r])
        self.show_vr_config(self.vrs[self.vr_ix_r])
        self.step.genStep("Validate BGP status. Peer1")
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_red[3]],appliance=self.spsessions[self.sp_ix_r],retry=20))
        self.step.genStep('Verify Appliance redistributes routes to BGP peer properly')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.sp2_local_lan))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.sp2_local_wan))
        #assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.sp1_local_lan))
        self.step.genStep('Verify Appliance learns routes from BGP peer properly')
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.sp2_peerVR_connctd_nw,**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep(("Verify BGP session is not affected when learning the prefix: 0.0.0.0/32 from BGP peer(PE)"))
        self.step.genStep("Get BGP up time")
        t1=self.session_age(self.sps[self.sp_ix_r],self.tb_params[self.bgp_red[3]])
        assert_true(t1,'Failed to get BGP seesion age: time_established')
        self.step.genStep(("Update BGP peer router config to adverdise the prefix: 0.0.0.0/32"))
        self.bgp_config_red_vr=['router bgp 200', ('network 0.0.0.0 mask 255.255.255.255'), 'end']
        self.ConfigVR(self.bgp_config_red_vr,VR=self.vrs[self.vr_ix_r])
        time.sleep(20)
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_red[3]],appliance=self.spsessions[self.sp_ix_r],retry=20))
        self.step.genStep(('Verify Appliance learns prefix 0.0.0.0/32 from BGP peer'))
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],('0.0.0.0/32'),**{'learned_bgp': 'True', 'state': 'UP'}))
        t2=self.session_age(self.sps[self.sp_ix_r],self.tb_params[self.bgp_red[3]])
        assert_true(t2,'Failed to get BGP seesion age: time_established')
        assert_true(int(t2)>int(t1), ('Looks like BGP session is re established after advertising prefix 0.0.0.0/32'))
        self.step.genStep('Verify Appliance redistributes routes to BGP peer properly')
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.sp2_local_lan))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.sp2_local_wan))
        #assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.sp1_local_lan))
        self.step.genStep('Verify Appliance learns routes from BGP peer properly')
        assert_true(self.verify_routes(self.sps[self.sp_ix_r],self.sp2_peerVR_connctd_nw,**{'learned_bgp': 'True', 'state': 'UP'}))
        self.step.genStep(('Verify Appliance is not subnet sharing the prefix 0.0.0.0/32'))
        assert_false(self.verify_routes(self.sps[self.sp_ix_d],('0.0.0.0/32'),1,1))

    def session_age(self,appliance,peer_ip):
        d=self.GetBGPstatus(appliance)
        if d.get('neighbor') != None:
            t=[x['time_established'] for x in d['neighbor']['neighborState'] if x['peer_ip'] == peer_ip]
            if len(t) == 0:
                logging.info('Failed to fetch parameter:"time_established" of peer:{}'.format(peer_ip))
                return False
            return t[0]
        return False
        
    def after(self):
        self.step.genStep("Clear configuration")
        self.ConfigVR(self.static_route_unconfig,VR=self.vrs[self.vr_ix_r])
        self.clear_bgp(VR=self.vrs[self.vr_ix_r])
        self.DisableBGP(self.sps[self.sp_ix_r])
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'')
