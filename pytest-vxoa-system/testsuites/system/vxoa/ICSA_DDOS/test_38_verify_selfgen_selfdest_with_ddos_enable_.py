import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.Automated,
    pytest.mark.vxoa_ddos_icsa,
    pytest.mark.test_38_verify_selfgen_selfdest_ddos_enable_custom_field_none
]
class Test_38_Verify_Selfgen_Selfdest_DDOS_Enable_Custom_Field_None(Systemvxoaicsaddos,TestCase):
    """
    VXOA-00XX: Test_38_Verify_Selfgen_Selfdest_DDOS_Enable_Custom_Field_None
    author: Srajappa
    Categiry/Group: vxoa_ddos_icsa
    Feature: Firewall Protection Profile
    Supported version: <redacted-ip>
    Description: Basic Funtionality test of Self-Gen and Self-Dest traffic (ICMP, TCP, UDP) before and after enabling DDOS
    Steps:
    1. Disable DDOS on ECVA and ECVB
    2. Send Self gen and self dest ICMP traffic and verify the flows
    3. Repeat step 2 for TCP and UDP
    4. Repeat step 2 and 3 with DDOS enabled, verify that the flows are DDOS monitored and not dropped
    Testcases Covered:
    1. Verify self destined traffic works with DDOS disabled.
    2. Verify self gen traffic works with DDOS disabled.
    3. Verify self destined traffic works with DDOS enabled.
    4. Verify self gen traffic works with DDOS enabled.
    5. Verify firewall protection profile with lan traffic.
    6. Verify firewall protection profile with wan traffic.
    """
    def init(self):
        self.nepks = self.getAllApplianceID()
        pass

    def test_38_verify_selfgen_selfdest_ddos_enable_custom_field_none(self):
        self.step.genStep("disable ddos in ecva and ecvb")
        status=self.disable_ddos(self.spsessions)
        assert_true(status)
        self.step.genStep("verify icmp traffic between tga and tgb")
        self.step.genStep("Verify Selfgen traffic with ping to <wanem_IP> from ECVA when lan0 interface is in blue segment")
        logger.info(self.testbed_params["WANEM_DPIP1"])
        self.sendallTraffic(src=self.sps[0], dst=self.wanem_info[0]['name'], src_ip=self.testbed_params['SP1_APPIP'],
                            ping=False, ping_sp=True, src_type='sp', dst_type='wanem', wanem_ip=self.testbed_params["WANEM_DPIP1"],
                            dst_ip=self.testbed_params["WANEM_DPIP1"])
        flow=self.GetFlowWithVrfId1(netpk=self.nepks[0],src=self.testbed_params["SP1_APPIP"],dst=self.testbed_params["WANEM_DPIP1"],protocol="icmp")
        assert_true(flow)
        self.abortSpTraffic(src=self.sps[0], only_source=True)
        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
        self.send_ping_or_tcp_or_udp(src_ip=self.testbed_params["TG1_DPIP"], dst_ip=self.testbed_params["TG2_DPIP"],
                                     tg=self.tg_ses[0], t_type="single", proto="tcp", dst_port="7015")
        flow = self.GetFlowWithVrfId1(netpk=self.nepks[0], src=self.testbed_params["TG1_DPIP"],
                                      dst=self.testbed_params["TG2_DPIP"], protocol="tcp", port="7015")
        assert_true(flow)

        self.send_ping_or_tcp_or_udp(src_ip=self.testbed_params["TG1_DPIP"], dst_ip=self.testbed_params["TG2_DPIP"],
                                     tg=self.tg_ses[0], t_type="single", proto="udp", dst_port="7016")
        flow = self.GetFlowWithVrfId1(netpk=self.nepks[0], src=self.testbed_params["TG1_DPIP"],
                                      dst=self.testbed_params["TG2_DPIP"], protocol="udp", port="7016")
        assert_true(flow)

        self.step.genStep("Abort traffic in tg's")
        for tg in self.tg_ses:
            self.ping_iperf_abort(src_tg=tg)
        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")

        status=self.enable_ddos(self.spsessions)
        assert_true(status)

        self.send_ping_or_tcp_or_udp(src_ip=self.testbed_params["TG1_DPIP"], tg=self.tg_ses[0], dst_ip=self.testbed_params["TG2_DPIP"],
                                     t_type="single", proto="icmp")
        flow=self.GetFlowWithVrfId1(netpk=self.nepks[0],src=self.testbed_params["TG1_DPIP"],dst=self.testbed_params["TG2_DPIP"],protocol="icmp")
        assert_true(flow)

        self.send_ping_or_tcp_or_udp(src_ip=self.testbed_params["TG1_DPIP"], dst_ip=self.testbed_params["TG2_DPIP"],
                                     tg=self.tg_ses[0], t_type="single", proto="tcp", dst_port="7015")
        flow = self.GetFlowWithVrfId1(netpk=self.nepks[0], src=self.testbed_params["TG1_DPIP"],
                                      dst=self.testbed_params["TG2_DPIP"], protocol="tcp", port="7015")
        assert_true(flow)
        self.send_ping_or_tcp_or_udp(src_ip=self.testbed_params["TG1_DPIP"], dst_ip=self.testbed_params["TG2_DPIP"],
                                     tg=self.tg_ses[0], t_type="single", proto="udp", dst_port="7016")
        flow = self.GetFlowWithVrfId1(netpk=self.nepks[0], src=self.testbed_params["TG1_DPIP"],
                                      dst=self.testbed_params["TG2_DPIP"], protocol="udp", port="7016")
        assert_true(flow)



    def tearDown(self):
        self.step.genStep("TearDown started")
        self.step.genStep("Abort traffic in tg's")
        for tg in self.tg_ses:
            self.ping_iperf_abort(src_tg=tg)
        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
        self.step.genStep("TearDown started")
        self.step.genInfo("Remove all existing profiles on ECVA i.e %s" % self.sps[0]['name'])
        pp_json = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
        pp_json['profiles'] = []
        pp_json['profileMaps'] = []
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], pp_json)


