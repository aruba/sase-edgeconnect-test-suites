import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_overlay,
    pytest.mark.overlays_sd_wan,
    pytest.mark.TestOverlaysSDWANTest25,
    pytest.mark.skip(reason="NA for VX applaince")
]
class TestOverlaysSDWANTest25(SystemVxoaOverlaysSDWANHighAvailabilityBondingPolicyLoss, FlowsHelpers, TestCase):
    """
    vxoa-4213:SDWAN HA Bonding Policy Torture Test 25
    author: ytan
    """

    def init_sps(self):
        self.spa = "a"
        self.spb = "b"

    def init(self):
        self.tgs = createSpecificTgInfos(["tga1", "tgb1"])  # This name is from Components section
        self.wanemsessions = [createWanemCliSession(0), createWanemCliSession(1)]

        #self.loss[0] is for wanem0, self.loss[1] is for wanem1,
        #self.loss[0][0] is for wanem0 eth1, self.loss[0][1] is for wanem0 eth2,
        #self.loss[1][0] is for wanem1 eth1, self.loss[1][1] is for wanem1 eth2,
        self.expect_lost_ratio = 15
        self.max_bw = 50000
        self.iperf_bw = 500.0
        self.duration = 580  # seconds

        self.wanem_loss = 5
        #loss_str = "%d %d 0 1"%(self.iperf_bw,self.iperf_bw)
        loss_str = "0 0 0 %d"%self.wanem_loss
        self.loss = [[loss_str, loss_str],
                     [loss_str, loss_str]
                     ]

    def add_Apply_Overlay(self):
        self.step.genStep("Delete all tunnels.")
        deleteTunnel(self.spsessions)

        self.step.genStep('Configure interface labels')
        self.restoreInterfaces(self.spsessions, self.sps)

        self.step.genStep("Delete all route policies.")
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))

        self.step.genStep("Configure lables for interfaces in Deployment page on both appliances.")
        self.gmsrest.pushLabels()

        self.ol = genRandomChar("alphabet", 8)
        self.step.genStep(
            "Add a new overlay '%s' with Boost License set to %s and apply it to appliances." % (self.ol, self.isBoost))
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        data = {"name": self.ol, "match": {"interfaceLabel": lan_labels[self.drive_data['lan_labels'][0]]},
                'boostTraffic': self.isBoost,
                "overlayFallbackOption": 2,
                "brownoutThresholds": {
                    "loss": self.wanem_loss,
                    "latency": 200,
                    "jitter": 200
                },
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]],
                                         wan_labels[self.drive_data['wan_labels'][1]]],
                             "backup": []}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=3, loops=40, interval=10)
        self.step.genStep("Wait for 60 secs.")
        time.sleep(60)

    def send_Verify_Traffic(self, server_tg, client_tg):
        self.step.genStep('Send udp traffic from TG1 to TG2 through ports %s.' % self.port)
        for i in range(10):
            fName = "nohup_%s.out" % self.port[0]
            server_tg['tgsess'].execute('nohup iperf3 -s -p %s > %s &' % (self.port[0], fName))
            time.sleep(10)
            client_tg['tgsess'].execute('nohup iperf3 -c %s -t %d -b %fM -l 8K -u -M 1400 -p %s --udp-counters-64bit > %s &' % (
            self.tb_para["tgb1-eth1"], self.duration, self.iperf_bw / 1000, self.port[0], fName))

            # sendTrafficsOnPortsByIperf(server_tg, client_tg, self.port, protocol='udp', bw='%sM'%(self.iperf_bw / 1000), duration=self.duration)
            # Need to sleep more time than send traffic duration to make sure flow is done before we parse flow logs
            self.step.genStep('Wait for %d seconds.' % (self.duration + 20))
            time.sleep(self.duration + 20)

            self.step.genStep('Parse flow logs.')
            result = self.parseFlowLogs(client_tg)
            self.step.genInfo(str(result))

            if 'lost_ratio' in list(result.keys()):
                assert_true(float(result['lost_ratio']) <= self.expect_lost_ratio)
                self.step.genStep('The case passed.')
                self.__abortSendTrafficsByIperf()
                break
            else:
                self.__abortSendTrafficsByIperf()
                time.sleep(2)

    def __abortSendTrafficsByIperf(self):
        self.tgs[0]['tgsess'].execute("killall iperf3")
        self.tgs[1]['tgsess'].execute("killall iperf3")

    def test_OverlaysSDWANTest25(self):
        self.systemVxoaOverlaysSDWANHighAvailabilityBondingPolicyLoss()


