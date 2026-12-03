import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress


pytestmark = [
    pytest.mark.systemtest_multivrf_10BGPpeer,
    pytest.mark.bgp_cfd
]
class test_multivrf_10BGPpeer(SystemVxoaBGPvrf, TestCase):
    '''
    author: vnatarajan
    '''
    def init(self):
        self.bgp_default=self.drive_data['Bgp_default']
        self.bgp_red=self.drive_data['Bgp_red']
        self.sp_ix_d=int(self.bgp_default[0])
        self.sp_ix_r=int(self.bgp_red[0])
        self.vr_ix_d=int(self.bgp_default[1])
        self.bgp_config_default={'asn':'100','rtr_id':(lab_credentials.get('ip_1679'))}
        self.bgp_config_default_neigh1={"remote_as": 200,'n_ip' : self.tb_params[self.bgp_default[3]]}
        self.bgp_config_default_vr=['router bgp 200', ' bgp log-neighbor-changes', 'redistribute connected', 'redistribute static', ' neighbor {} remote-as 100'.format(self.tb_params[self.bgp_default[2]]), 'exit', 'exit']
        self.loopback_interface=['Loopback0', 'Loopback1', 'Loopback2', 'Loopback3', 'Loopback4', 'Loopback5', 'Loopback6', 'Loopback7', 'Loopback8', 'Loopback9']
        self.loopback_ip=[(lab_credentials.get('ip_2734')), (lab_credentials.get('ip_2736')), (lab_credentials.get('ip_2738')), (lab_credentials.get('ip_2740')), (lab_credentials.get('ip_2742')), (lab_credentials.get('ip_2744')), (lab_credentials.get('ip_2746')), (lab_credentials.get('ip_2748')), (lab_credentials.get('ip_2750')), (lab_credentials.get('ip_2752')) ]
        self.loopback_interface_sp=['lo1','lo2','lo3','lo4','lo5','lo6','lo7','lo8','lo9','lo10']
        self.loopback_ip_sp=[(lab_credentials.get('ip_2794')), (lab_credentials.get('ip_2795')),(lab_credentials.get('ip_2796')),(lab_credentials.get('ip_2797')),(lab_credentials.get('ip_2798')),(lab_credentials.get('ip_2799')),(lab_credentials.get('ip_2800')),(lab_credentials.get('ip_2802')),(lab_credentials.get('ip_2803')),(lab_credentials.get('ip_2804')),]
        self.loopback_config_default={'interface':'lo3','ip': (lab_credentials.get('ip_2802')), 'mask' : '24', 'vrf' : 'Default', 'zone' : 'Default'}

        self.next_hop={'appliance_static_nxthop': self.tb_params[self.bgp_default[3]], 'vr_static_nxthop' : self.tb_params[self.bgp_default[2]]}


    def test_multivrf_10BGPpeer(self):
        self.step.genStep("Clear BGP configuration on VR")
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_r])
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'')

        self.step.genStep("Configure loopback interface on VR")
        for interface,ip in zip(self.loopback_interface,self.loopback_ip):
            cmd=['interface {}'.format(interface), ('ip address {} 255.255.255.0').format(ip), 'no shutdown', 'end']
            self.ConfigVR(cmd,VR=self.vrs[self.vr_ix_d])
        self.step.genStep("Add static route on VR")
        lp_data={}
        for interface,ip in  zip(self.loopback_interface_sp,self.loopback_ip_sp):
            lp_data.update({interface:{"admin": 'true',"ipaddr" : ip, "nmask": 24, "zone": 'Default', "vrf_id" : 'Default'}})
            nw=str(ipaddress.ip_network(str(ip+'/24'),strict=False).network_address)
            cmd=[('ip route {} 255.255.255.0 {}').format(nw,self.next_hop['vr_static_nxthop'])]
            self.ConfigVR(cmd,VR=self.vrs[self.vr_ix_d])
        self.step.genStep("Configure loopback interface on Appliance")
        self.addloopback_vrf(sps=[self.sps[self.sp_ix_d]],multiple=True,loopback_data=lp_data)
        self.step.genStep("Configure static route on appliance")
        nw_vr=str(ipaddress.ip_network(str(self.loopback_ip[0]+'/16'),strict=False))
        self.create_static_route(self.sps[self.sp_ix_d],'Default',subnet=nw_vr,nhop=self.next_hop['appliance_static_nxthop'])
        self.step.genStep("Configure BGP on Appliance and VR")
        self.configbgp(self.sps[self.sp_ix_d],**self.bgp_config_default)
        for interface,ip_sp,ip_vr in zip(self.loopback_interface,self.loopback_ip_sp,self.loopback_ip):
            self.bgp_config_default_neigh1={"remote_as": 200, 'n_ip' : ip_vr,'type': 'PE-router', 'rtmap_inbound' : 'default_rtmap_bgp_inbound_pe', 'rtmap_outbound' : 'default_rtmap_bgp_outbound_pe'}
            self.bgp_config_default_vr=['router bgp 200', 'redistribute static', ' neighbor {} remote-as 100'.format(ip_sp),'neighbor {} update-source {}'.format(ip_sp,interface), 'neighbor {} ebgp-multihop 4'.format(ip_sp), 'end']
            self.ConfigBGPNeighbour(self.sps[self.sp_ix_d],**self.bgp_config_default_neigh1)
            self.ConfigVR(self.bgp_config_default_vr,VR=self.vrs[self.vr_ix_d])
            self.show_vr_config(self.vrs[self.vr_ix_d])
            self.step.genStep("Validate BGP status")
            assert_true(self.ValidateBGPStatus(ip_vr,appliance=self.spsessions[self.sp_ix_d],retry=20))

        self.step.genStep("Disable BGP")
        self.bgp_config_default.update({'enable': 'false'})
        self.configbgp(self.sps[self.sp_ix_d],**self.bgp_config_default)
        time.sleep(30)
        self.step.genStep("Enable BGP")
        self.bgp_config_default.update({'enable': 'true'})
        self.configbgp(self.sps[self.sp_ix_d],**self.bgp_config_default)
        for ip in self.loopback_ip:
            assert_true(self.ValidateBGPStatus(ip,appliance=self.spsessions[self.sp_ix_d],retry=20))

    def after(self):
        self.step.genStep("Clear configuration")
        self.delete_static_routes(self.sps[self.sp_ix_d])
        self.update_loopback(self.sps[self.sp_ix_d])
        for ip in self.loopback_ip_sp:
            nw=str(ipaddress.ip_network(str(ip+'/24'),strict=False).network_address)
            cmd=[('no ip route {} 255.255.255.0').format(nw)]
            self.ConfigVR(cmd,VR=self.vrs[self.vr_ix_d])
        self.step.genStep("un Configure loopback interface on VR")
        for interface in self.loopback_interface:
            cmd=['no interface {}'.format(interface), 'end']
            self.ConfigVR(cmd,VR=self.vrs[self.vr_ix_d])
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'')
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_r])
        self.delete_static_routes(self.sps[self.sp_ix_d])
