import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_SameSubneton2BGPPeer,
    pytest.mark.bgp_cfd_nonvrf,
    pytest.mark.test_TE_1344_broadcast_mac_for_slash_31
]
class test_TE_1344_broadcast_mac_for_slash_31(SystemVxoaBGPCFD, TestCase):
    '''
     VXOA-Broadcast MAC being used for /31 next-hops
        Steps:
        1.configure /31 ip on ecva and vr
        2.Configure eBGP session between ecva and VR1
        3.Configure "system ip-broadcast enable" on DUT cli
        4.ping the TG from DUT using the /31 interface as the source i.e <redacted-ip> ---> <redacted-ip>
        5.Take a tcpdump on the outgoing /31 interface with -e option for capturing L2 headers. Verify that the ICMP
        echo requests are going out with a destination mac address of ff:ff:ff:ff:ff:ff
        author: jkumar
    '''
    def init(self):
        self.bgp_default=self.drive_data['Bgp_default']
        self.sp_ix_d=int(self.bgp_default[0])
        self.vr_ix_d=int(self.bgp_default[1])
        self.slash_31_ip_vr=(lab_credentials.get('ip_1889'))
        self.bgp_config_default={'asn':'100','rtr_id':(lab_credentials.get('ip_1679'))}
        self.bgp_config_red={'asn':'300','rtr_id':(lab_credentials.get('ip_1680'))}
        self.bgp_config_default_neigh1={"remote_as": 200,'n_ip' : self.slash_31_ip_vr}
        self.bgp_config_default_vr=['router bgp 200', ' bgp log-neighbor-changes', 'redistribute connected', 'redistribute static', ' neighbor {} remote-as 100'.format(self.tb_params[self.bgp_default[2]]),'neighbor {} prefix-list no-managment out'.format(self.tb_params[self.bgp_default[2]]), 'exit', 'exit']
        a=self.drive_data['Bgp_default_learned_nw_appliance']
        c=self.drive_data['Bgp_default_learned_nw_vr']
        self.bgp_learned_route_default_sp='.'.join(self.tb_params[a[0]].split('.')[0:-1])+'.0/'+a[1]
        self.bgp_learned_route_default_vr='.'.join(self.tb_params[c[0]].split('.')[0:-1])+'.0/'+c[1]
        self.static_route_default_nxthop=self.tb_params[self.drive_data['Bgp_default_tg'][0]]
        self.static_route_default=[('ip route ' + lab_credentials.get('ip_0220') + ' 255.255.255.0 {}').format(self.static_route_default_nxthop), 'exit']
        self.unconfig_static_route=[('no ip route ' + lab_credentials.get('ip_0220') + ' 255.255.255.0'), 'exit']
        self.terdown_vr_cmd = ['interface gigabitEthernet 1',('ip address ' + lab_credentials.get('ip_1890') + ' 255.255.255.0')]
        self.terdown_ecva_cmd = ('system router rtr2 ip ' + lab_credentials.get('ip_1888') + ' /24 nexthop ' + lab_credentials.get('ip_1900') + ' vlan 0')

    def change_deployment_of_appliance(self):
        self.step.genInfo("change_deployment_of_appliance")
        app1_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.deep_app1_deployment = copy.deepcopy(app1_deployment)
        app1_deployment["modeIfs"][1]["applianceIPs"][0]['mask'] = 31
        app1_deployment["modeIfs"][1]["applianceIPs"][0]['wanNexthop'] = self.slash_31_ip_vr
        appliancePostBySp(RestURL.DEPLOYMENT, app1_deployment, self.sps[0])
        time.sleep(180)

    def revert_deployment_changes_of_appliance(self):
        self.step.genInfo("revert_deployment_changes_of_appliance")
        appliancePostBySp(RestURL.DEPLOYMENT, self.deep_app1_deployment, self.sps[0])
        time.sleep(120)

    def test_TE_1344_broadcast_mac_for_slash_31(self):
        self.step.genStep("configure /31 ip address on lan0 and vr")
        # self.spsessions[0].execute("system ip-broadcast enable")
        self.change_deployment_of_appliance()
        cmd=['interface gigabitEthernet 1',('ip address ' + lab_credentials.get('ip_1889') + ' 255.255.255.254')]
        self.ConfigVR(cmd, VR=self.vrs[self.vr_ix_d])
        self.step.genStep("Clear BGP configuration on VR")
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.step.genStep("Configure BGP on Appliance")
        self.configbgp(self.sps[self.sp_ix_d],**self.bgp_config_default)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_d],**self.bgp_config_default_neigh1)
        self.step.genStep("Configure BGP on VR")
        self.ConfigVR(self.bgp_config_default_vr,VR=self.vrs[self.vr_ix_d])
        self.show_vr_config(self.vrs[self.vr_ix_d])
        time.sleep(90)
        self.step.genStep("Validate BGP status")
        assert_true(self.ValidateBGPStatus(self.slash_31_ip_vr,appliance=self.spsessions[self.sp_ix_d],retry=10))
        self.step.genStep("ip-broadcast enable")
        self.spsessions[0].execute("no system ip-broadcast enable")
        self.spsessions[0].execute("system ip-broadcast enable")
        self.step.genStep("start ping to ping TGa2 eth1 from ecva")
        self.ping_tg_from_appliance()
        self.verify_broadcast_mac_on_traffic()
    def ping_tg_from_appliance(self):

        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("nohup ping -I lan1 %s > /dev/null &" % self.static_route_default_nxthop)
        applianceShellToCli(self.spsessions[0])


    def verify_broadcast_mac_on_traffic(self,allow=False):
        """
                Verify flow exits with tcpdump with out broadcast MAC
                :return:
                """
        applianceCliToShell(self.spsessions[0])
        self.step.genStep("Run tcpdump on  ecva: tcpdump -ni lan1 -e icmp")
        self.spsessions[0].execute(
            "nohup /usr/sbin/tcpdump -ni lan1 -e icmp > /tmp/tcpdump.log &" )
        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)
        self.step.genInfo("Abort tcpdump.")
        self.spsessions[0].execute("killall -9 ping")
        output = self.spsessions[0].execute("cat /tmp/tcpdump.log")
        self.step.genInfo("verify the Broadcast MAC in traffic")
        assert_equal(bool(re.findall(r'ff:ff:ff:ff:ff:ff', output)), False,"Broadcast MAC is used for /31 next-hops")
        assert_true('ICMP echo reply' in output)
        self.spsessions[0].execute("rm -rf /tmp/tcpdump.log")
        applianceShellToCli(self.spsessions[0])

    def after(self):
        self.step.genStep("Clear configuration")
        self.revert_deployment_changes_of_appliance()
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.ConfigVR(self.terdown_vr_cmd,VR=self.vrs[self.vr_ix_d])





