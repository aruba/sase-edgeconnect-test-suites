import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_app_web_proxy,
    pytest.mark.application_web_proxy,
    pytest.mark.test_app_web_proxy_with_self_generated_traffic,
    pytest.mark.skip()
]
class TestWebProxyWithSelfGeneratedTraffic(SystemVxoaAppWebProxyTemp, TestCase):
    """
    VXOA-41540:ILRM,check interaction with self gen traffic
    author: Roxanne
    """
    def init(self):
        pass

    def configPolicy(self):
        self.configACLPolicy()
        self.enableBoostLicense()
        self.configOverlay()
        #self.configRoutePolicy()

    def configOverlay(self):
        deleteTunnel(self.spsessions)
        self.step.genStep("Add a new overlay '%s' with boost license and apply it to appliances." % self.overlay_name)
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                "boostTraffic": True,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": []}
                }
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)

        self.step.genStep("Verify overlay(count:1)/underlay(count:1) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=2)

    def enableBoostLicense(self):
        for i, sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
            self.step.genStep("Enable boost license on Appliance %s" % app)
            sess.execute('system eclicense boost bandwidth 500')
            sess.execute('system eclicense boost enable')

    def verifyFlow(self, src_ip, dst_ip, port, sp):
        """
        Verify flow application is correctly by checking flow details.
        """
        details = self.getFlowDetailRest(src_ip, dst_ip, port, sp)
        if self.beyond818:
            act_detected = details['General']['Stats']['Web Proxy Detected']
            self.step.genInfo(
                "Verify flow details-Web Proxy Detected: Actual: %s, Expected: %s." % (act_detected, 'No'))
            assert_equal(act_detected, 'No')

    def getFlowDetailRest(self, src_ip, dst_ip, port, sp):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        :param src_ip:
        :param dst_ip:
        :param port:
        :param sp:
        :return:
        """
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        self.step.genInfo(flows)
        flow = \
            [x for x in flows if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])][0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def test_app_web_proxy_with_self_generated_traffic(self):
        self.configPolicy()
        self.before()
        self.clearFlows()
        self.sendTrafficThroughLocalProxyServer()
        # verify appliance A self-generated traffic
        self.verifyFlow(self.tb_para['SP1_APPIP'], self.tb_para['WANEM_DPIP1'], '0', self.sps[0])
        self.verifyFlow(self.tb_para['SP3_APPIP'], self.tb_para['WANEM2_DPIP1'], '0', self.sps[0])
        self.abortTraffic()

        self.sendTrafficThroughLocalProxyServer(False)
        # verify appliance B self-generated traffic
        self.verifyFlow(self.tb_para['SP2_APPIP'], self.tb_para['WANEM_DPIP2'], '0', self.sps[1])
        self.verifyFlow(self.tb_para['SP4_APPIP'], self.tb_para['WANEM2_DPIP2'], '0', self.sps[1])
        self.abortTraffic()

