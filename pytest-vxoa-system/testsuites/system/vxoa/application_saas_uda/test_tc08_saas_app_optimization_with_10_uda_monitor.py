import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_saas_uda_temp import *

pytestmark = [
    pytest.mark.systemtest_saas_user_define_application,
    pytest.mark.systemtest_saas_user_define_application_vrf,
    pytest.mark.test_tc08_saas_app_optimization_with_10_uda_monitor
]
class TestSaasAppOptimizationWith10UdaMonitor(SystemVxoaSaasUdaTemp, TestCase):
    """
    VXOA-57990: Testcase for verification of SaaS monitoring when 10 user defined applications are configured and traffic matching all the SaaS application are generated
    SaaS_0023 -
    author: mchavda
    """
    def test_tc08_saas_app_optimization_with_10_uda_monitor(self):
        # Ecorg
        # app_list = [
        #     {"subnet": self.subnet_1, "reachableIp": self.reachableIp_1, "pingMethod": "TCP", "pingPort": 443},
        #     {"subnet": self.subnet_112, "reachableIp": self.reachableIp_112, "pingMethod": "TCP", "pingPort": 443}]

        app_list = [
             {"subnet": self.subnet_1, "reachableIp": self.reachableIp_1, "pingMethod": "TCP", "pingPort": 443}]

        # Baidutest
        app_list_2 = [
            {"subnet": self.subnet_2, "reachableIp": self.reachableIp_2, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_3, "reachableIp": self.reachableIp_3, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_4, "reachableIp": self.reachableIp_4, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_21, "reachableIp": self.reachableIp_21, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_31, "reachableIp": self.reachableIp_31, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_41, "reachableIp": self.reachableIp_41, "pingMethod": "TCP", "pingPort": 443}]
        # Athenahealthtest
        app_list_3 = [
            {"subnet": self.subnet_6, "reachableIp": self.reachableIp_6, "pingMethod": "TCP", "pingPort": 443}]
        # Incapsulatest
        app_list_4 = [
            {"subnet": self.subnet_10, "reachableIp": self.reachableIp_10, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_101, "reachableIp": self.reachableIp_101, "pingMethod": "TCP", "pingPort": 443}]
        # Constantcontacttest
        app_list_5 = [
            {"subnet": self.subnet_11, "reachableIp": self.reachableIp_11, "pingMethod": "TCP", "pingPort": 443}]
        # Bluejeanstest
        app_list_6 = [
            {"subnet": self.subnet_12, "reachableIp": self.reachableIp_12, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_121, "reachableIp": self.reachableIp_121, "pingMethod": "TCP", "pingPort": 443}]
        # Flipkarttest
        app_list_7 = [
            {"subnet": self.subnet_13, "reachableIp": self.reachableIp_13, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_131, "reachableIp": self.reachableIp_131, "pingMethod": "TCP", "pingPort": 443}]
        # Leafgrouptest
        app_list_8 = [
            {"subnet": self.subnet_14, "reachableIp": self.reachableIp_14, "pingMethod": "TCP", "pingPort": 443}]
        # Jdtest
        app_list_9 = [
            {"subnet": self.subnet_15, "reachableIp": self.reachableIp_15, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_16, "reachableIp": self.reachableIp_16, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_151, "reachableIp": self.reachableIp_151, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_161, "reachableIp": self.reachableIp_161, "pingMethod": "TCP", "pingPort": 443}]
        # Stackexchangetest
        app_list_10 = [
            {"subnet": self.subnet_18, "reachableIp": self.reachableIp_18, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_181, "reachableIp": self.reachableIp_181, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_182, "reachableIp": self.reachableIp_182, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_183, "reachableIp": self.reachableIp_183, "pingMethod": "TCP", "pingPort": 443}]

        self.step.genStep("Add uda named Ecorg:")
        self.addUserdefinedSaasApplication(self.appName, self.saasid, self.domain, app_list)
        for index in range(2, 11):
            self.step.genStep("Add uda named {}:".format(eval("self.appName_{0}".format(index))))
            self.addUserdefinedSaasApplication(eval("self.appName_{}".format(index)),
                                               eval("self.saasid_{}".format(index)),
                                               eval("self.domain_{}".format(index)),
                                               eval("app_list_{}".format(index)))

        appName_list = [self.appName_2, self.appName_3, self.appName_4, self.appName_5, self.appName_6,
                        self.appName_7, self.appName_8, self.appName_9, self.appName_10]

        self.step.genStep("Synchronize appliance configuration.")
        self.verifyUDAonGMs()
        self.synchronizeApplianceConfiguration()

        self.verifyAppSync(self.sp1)
        self.verifyAppSync(self.sp2)
        for ind in range(2,11):
            self.verifyAppSync(self.sp1, saas_id=eval("self.saasid_{}".format(ind)))
            self.verifyAppSync(self.sp2, saas_id=eval("self.saasid_{}".format(ind)))

        self.changeSaasOptimizeAdvertiseOnAppliance(client_enabled=True, advertise_value=True, rtt_threshold=10)
        for appname in appName_list:
            self.changeSaasOptimizeAdvertiseOnAppliance(sps=self.sps, client_enabled=True, advertise_value=True, rtt_threshold=10, appName=appname)

        self.verifyAppMonitor(self.sp1)
        self.verifyAppMonitor(self.sp2)
        domain_list = [self.domain_2, self.domain_3, self.domain_4, self.domain_5,
                       self.domain_6, self.domain_7, self.domain_8, self.domain_9,
                       self.domain_10]
        ip_addr_list = [[self.reachableIp_2, self.reachableIp_3, self.reachableIp_4, self.reachableIp_21, self.reachableIp_31, self.reachableIp_41],
                        [self.reachableIp_6],
                        [self.reachableIp_10, self.reachableIp_101],
                        [self.reachableIp_11],
                        [self.reachableIp_12, self.reachableIp_121],
                        [self.reachableIp_13, self.reachableIp_131],
                        [self.reachableIp_14],
                        [self.reachableIp_15, self.reachableIp_151, self.reachableIp_16, self.reachableIp_161],
                        [self.reachableIp_18, self.reachableIp_181, self.reachableIp_182, self.reachableIp_183]]
        for ind, appname in enumerate(appName_list):
            self.verifyAppMonitor(self.sp1, app=appname, domain=domain_list[ind],
                                  ip_addr=ip_addr_list[ind])
            self.verifyAppMonitor(self.sp2, app=appname, domain=domain_list[ind],
                                  ip_addr=ip_addr_list[ind])

        self.verifyActiveDomainCli(domain=self.domain_ping)
        for domain in domain_list:
            self.verifyActiveDomainCli(domain=domain)
        time.sleep(60)
        self.sendTraffic(domain=self.domain_ping)
        self.sendTraffic(domain=self.domain_4_ping)
        self.sendTraffic(domain=self.domain_5_ping)
        self.sendTraffic(domain=self.domain_8_ping)
        time.sleep(20)

        ecva_flow_details_1 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip1},
            # {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain', 'value':
            #     self.domain_ping + " " + self.flow_dst_domain},
            self.dns,
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_ecvb},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_ecvb},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application',
             'value': "%s (address-map)" % self.appName},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Status',
             'value': 'Yes'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_domain=self.domain_ping, sp=self.sp1, port=443,
                                          multiple_details=True, expected_flow_details=ecva_flow_details_1,
                                          ended_flow=True, end_time='5m'))

        ecvb_flow_details_1 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip1},
            # {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain', 'value':
            #     self.domain_ping + " " + self.flow_dst_domain},
            self.dns,
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_ecva},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_ecva},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application',
             'value': "%s (address-map)" % self.appName},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Status',
             'value': 'Yes'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_domain=self.domain_ping, sp=self.sp2, port=443,
                                          multiple_details=True, expected_flow_details=ecvb_flow_details_1,
                                          ended_flow=True, end_time='5m'))

        if self.beyond9000:
            self.dns4 = {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain',
                   'value': self.domain_4_ping + " " + self.flow_dst_domain}
            if self.beyond9520:
                self.dns4 = {'section': 'AVC/DNS', 'sub_section': 'DNS',
                             'flow_field': 'First Packet Dst Domain',
                             'value': self.domain_4_ping}
        else:
            self.dns4 = {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'IP2 Domain',
                   'value': self.domain_4_ping}
        ecva_flow_details_4 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip1},
            # {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain', 'value':
            #     self.domain_4_ping + " " + self.flow_dst_domain},
            self.dns4,
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_ecvb},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_ecvb},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application',
             'value': "%s (address-map)" % self.appName_4},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Status',
             'value': 'Yes'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_domain=self.domain_4_ping, sp=self.sp1, port=443,
                                          multiple_details=True, expected_flow_details=ecva_flow_details_4,
                                          ended_flow=True, end_time='5m'))

        ecvb_flow_details_4 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip1},
            # {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain', 'value':
            #     self.domain_4_ping + " " + self.flow_dst_domain},
            self.dns4,
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_ecva},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_ecva},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application',
             'value': "%s (address-map)" % self.appName_4},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Status',
             'value': 'Yes'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_domain=self.domain_4_ping, sp=self.sp2, port=443,
                                          multiple_details=True, expected_flow_details=ecvb_flow_details_4,
                                          ended_flow=True, end_time='5m'))

        if self.beyond9000:
            self.dns5 = {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain',
                   'value': self.domain_5_ping + " " + self.flow_dst_domain}
        else:
            self.dns5 = {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'IP2 Domain',
                   'value': self.domain_5_ping}

        ecva_flow_details_5 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip1},
            # {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain', 'value':
            #     self.domain_5_ping + " " + self.flow_dst_domain},
            self.dns5,
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_ecvb},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_ecvb},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application',
             'value': "%s (address-map)" % self.appName_5},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Status',
             'value': 'Yes'}]
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_domain=self.domain_5_ping, sp=self.sp1, port=443,
                                  multiple_details=True, expected_flow_details=ecva_flow_details_5,
                                  ended_flow=True, end_time='5m'))

        ecvb_flow_details_5 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip1},
            # {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain', 'value':
            #     self.domain_5_ping + " " + self.flow_dst_domain},
            self.dns5,
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_ecva},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_ecva},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application',
             'value': "%s (address-map)" % self.appName_5},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Status',
             'value': 'Yes'}]
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_domain=self.domain_5_ping, sp=self.sp2, port=443,
                                  multiple_details=True, expected_flow_details=ecvb_flow_details_5,
                                  ended_flow=True, end_time='5m'))


        if self.beyond9000:
            self.dns8 = {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain',
                   'value': self.domain_8_ping + " " + self.flow_dst_domain}
        else:
            self.dns8 = {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'IP2 Domain',
                   'value': self.domain_8_ping}
        ecva_flow_details_8 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip1},
            # {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain', 'value':
            #     self.domain_8_ping + " " + self.flow_dst_domain},
            self.dns8,
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_ecvb},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_ecvb},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application',
             'value': "%s (address-map)" % self.appName_8},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Status',
             'value': 'Yes'}]
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_domain=self.domain_8_ping, sp=self.sp1, port=443,
                                  multiple_details=True, expected_flow_details=ecva_flow_details_8,
                                  ended_flow=True, end_time='5m'))

        ecvb_flow_details_8 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip1},
            # {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain', 'value':
            #     self.domain_8_ping + " " + self.flow_dst_domain},
            self.dns8,
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_ecva},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_ecva},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application',
             'value': "%s (address-map)" % self.appName_8},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Status',
             'value': 'Yes'}]
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_domain=self.domain_8_ping, sp=self.sp2, port=443,
                                  multiple_details=True, expected_flow_details=ecvb_flow_details_8,
                                  ended_flow=True, end_time='5m'))

    def tearDown(self):
        try:
            self.step.genStep("Restore settings as part of Tear down process.")
            for ind in range(2, 11):
                self.deleteGmsUserdefinedSaasApplication(saasid=eval("self.saasid_{}".format(ind)))
            self.synchronizeApplianceConfiguration()
            self.verifyAppSync(self.sp1, saas_id=self.saasid_10, find=False)
            self.verifyAppSync(self.sp2, saas_id=self.saasid_10, find=False)
            self.abortTraffic()
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
            time.sleep(200)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
