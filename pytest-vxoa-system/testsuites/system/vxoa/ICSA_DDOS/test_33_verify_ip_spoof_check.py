import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_ddos_icsa_mini,
    pytest.mark.vxoa_ddos_icsa,
    pytest.mark.test_33_verify_ip_spoof_check
]
class Test_33_Verify_IP_Spoof_Check(Systemvxoaicsaddos,TestCase):
    """
    VXOA-00XX: Test_33_Verify_IP_Spoof_Check
    author: <redacted>
    Categiry/Group: vxoa_ddos_icsa
    Feature: Firewall Protection Profile
    Supported version: <redacted-ip>
    Description: Verify source IP Spoof check or Reverse Path Forwarding
    Steps:
    1. Configure FPP with IP_Spoof check enabled.
    2. Send spoofed traffic with various address and verify that the traffic are dropped
    3. Send spoofed traffic from wrong ingress interface, verify that the traffic are dropped
    Testcase Covered:
    1. Verify packets with martian address (0.0.0.0, 224.x.x.x, 240.x.x.x, 127.x.x.x) are dropped.
    2. Verify packets are dropped if no route present for the source IP address of the ingress packets.
    3. Verify packets with any src are allowed only through the interface with default route and not on other interfaces.
    4. Verify packets are dropped if the route for the source Is present via different interface than the ingress interface.
    5. Verify packets are from all source from wan is allowed if best default route is on wan side.
    6. Verify packets from wan are dropped if best default route is via lan interfaces.
    7. Verify packets are dropped from wan interface if the route for source is via lan interface.
    8. Verify that packets are allowed for tunnel traffic.
    9. Verify source IP spoof check by disabling the config.
    """
    def init(self):
        self.profile_name = "IP_Spoof"
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.zone_name = "Default"
        self.seg_name = "Default"
        self.profile_name = "IP_Spoof"
        self.security_settings="IP_Spoof"
        self.preset_threshold_type = "default"
        self.src_ip = (lab_credentials.get('ip_2050'))
        self.testbed_params = unittest_globals.UnitTestGlobals.getTestbed().testbed['parameters']
        self.dst_ip = self.testbed_params["TG2_DPIP"]
        self.tga_eth1_ip = self.getIntfIP(sess= self.tg_ses[0],intf="eth1",cli_type='tgcli')
        self.martian_add = [(lab_credentials.get('ip_3141')),(lab_credentials.get('ip_2728'))]
        self.ol_name = "IP_Spoof"
        pass

    def before(self):
        pass

    def test_33_verify_ip_spoof_check(self):
        self.init()
        self.nepk_list = self.getAllApplianceID()
        self.step.genInfo("Get Zone Id's for ")
        zone_id = self.get_seg_zone_id(zone_name=self.zone_name,seg_name=self.seg_name )
        self.step.genInfo("Remove all existing profiles on ECVA i.e %s"%self.sps[0]['name'])
        protection_profile = {
                              "profileMaps":[],
                              "profiles":[]
                              }
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], protection_profile)
        self.step.genInfo("Configure a protection profile with IP spoof check enabled")
        profile_maps = [[zone_id,self.profile_name]]
        self.add_firewall_protection_profile(security_settings=self.security_settings,sp_nepk=self.nepk_list[0],profile_name=self.profile_name,profile_maps=profile_maps,ZoneId=zone_id,preset_threshold_type=self.preset_threshold_type)
        self.spsessions[0].execute("clear ddos stats")
        self.clear_config(tg=self.tg_ses[0], sess=self.spsessions[0])
        self.step.genStep("Send IP Spoof packets with no route")
        self.send_ping_or_tcp_or_udp(tg=self.tg_ses[0],src_ip=self.src_ip, dst_ip=self.dst_ip, t_type="ip_spoof")
        time.sleep(20)
        self.verify_ip_spoof_counter(sess=self.spsessions[0], spoof_type="No Route", src_seg=self.seg_name, src_zone=self.zone_name)
        self.step.genStep("Send IP Spoof packets with martian address")
        for src_ip in self.martian_add:
            self.spsessions[0].execute("clear ddos stats")
            self.send_ping_or_tcp_or_udp(tg=self.tg_ses[0],src_ip=src_ip, dst_ip=self.dst_ip, t_type="ip_spoof")
            time.sleep(20)
            self.verify_ip_spoof_counter(sess=self.spsessions[0], spoof_type="Martian Addr", src_seg=self.seg_name,
                                         src_zone=self.zone_name)

        self.step.genStep("Verify packets from  wan are dropped if best default route is via lan interfaces")
        self.step.genStep("Verify IP Spoof for Wrong ingress interface counters")
        self.spsessions[0].execute("clear ddos stats")
        wrong_ingress_ip = '.'.join(re.split(r'\.', self.sp0_wan1_ip)[0:3]) + '.26'
        self.send_ping_or_tcp_or_udp(tg=self.tg_ses[0],src_ip=wrong_ingress_ip, dst_ip=self.dst_ip, t_type="ip_spoof")
        time.sleep(20)

        """self.verify_ip_spoof_counter(sess=self.spsessions[0], spoof_type="Wrong ingress interface", src_seg=self.seg_name,
                                     src_zone=self.zone_name)""" #9.3 changes

        self.verify_ip_spoof_counter(sess=self.spsessions[0], spoof_type="No Route",
                                     src_seg=self.seg_name,
                                     src_zone=self.zone_name)

        self.step.genStep("Verify packets from wan are dropped if the route for source is via lan interfaces")
        self.step.genStep('add a dummy route for the src_ip to be from the lan side')
        self.spsessions[0].execute("clear ddos stats")
        self.spsessions[0].execute('config terminal')
        ip_prefix= (lab_credentials.get('ip_1901') + "/24")
        self.spsessions[0].execute('subnet %s nexthop %s interface lan0 dir from-lan'%(ip_prefix,self.tga_eth1_ip))
        wrong_src_ip = '.'.join(re.split(r'\.', ip_prefix)[0:3]) + '.26'
        self.send_ping_or_tcp_or_udp(tg=self.wanem1_sess, src_ip=wrong_src_ip, dst_ip=self.tga_eth1_ip, t_type="ip_spoof")
        time.sleep(20)
        self.verify_ip_spoof_counter(sess=self.spsessions[0], spoof_type="Wrong ingress interface",
                                     src_seg=self.seg_name,
                                     src_zone=self.zone_name)

        self.step.genStep("Verify source IP spoof check by disabling the config.")
        self.spsessions[0].execute("clear ddos stats")
        self.spsessions[0].execute('config terminal')


        self.step.genStep("Verify packets with any source are allowed only through the interface with default route and not on other interfaces")
        self.spsessions[0].execute("clear ddos stats")
        ip=re.split(r'\.', self.sp0_wan1_ip)
        any_src_ip = str(ip[0]) + '.26.' + '.'.join(ip[1:3])
        self.clear_config(tg=self.tg_ses[0], sess=self.spsessions[0])
        self.send_ping_or_tcp_or_udp(tg=self.wanem1_sess, src_ip=any_src_ip, dst_ip=self.tga_eth1_ip, t_type="ip_spoof")
        self.verify_ddos_flow(sess=self.spsessions[0],src_seg=self.seg_name,src_zone=self.zone_name,proto="ICMP",max_action='None')

        self.step.genStep("Configure overlay")
        self.configInterfaceLabel()
        self.configOverlayManagerProperties()
        self.configACL()
        self.createOverlay()
        self.step.genStep("Overlay is configured and Tunnels are Up")
        self.step.genInfo("Verify that packets are allowed for tunnel traffic.")
        self.spsessions[0].execute("clear ddos stats")
        self.send_ping_or_tcp_or_udp(tg=self.tg_ses[0], src_ip=self.tga_eth1_ip, dst_ip=self.dst_ip, t_type="ip_spoof")
        self.verify_ddos_flow(sess=self.spsessions[0], src_seg=self.seg_name, src_zone=self.zone_name, proto="ICMP",
                              max_action='None')

        pp_json= getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
        self.step.genInfo(pp_json)
        pp_json['profiles'][0]['spoof_check'] = False
        #'spoof_check'
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0],pp_json)
        time.sleep(20)
        self.send_ping_or_tcp_or_udp(tg=self.tg_ses[0], src_ip=self.tga_eth1_ip, dst_ip=self.dst_ip, t_type="ip_spoof")
        self.verify_ddos_flow(sess=self.spsessions[0], src_seg=self.seg_name, src_zone=self.zone_name, proto="ICMP",
                              max_action='None')

    def tearDown(self):
        self.step.genStep("TearDown started")
        self.step.genInfo("Remove all existing profiles on ECVA i.e %s" % self.sps[0]['name'])
        pp_json = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
        pp_json['profiles'] = []
        pp_json['profileMaps'] = []
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], pp_json)