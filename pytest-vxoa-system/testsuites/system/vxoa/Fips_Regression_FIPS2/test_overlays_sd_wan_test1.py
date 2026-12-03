import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.FIPS_Regression_FIPS2,
    pytest.mark.FIPS_Regression_VRF_FIPS2,
    pytest.mark.FIPSTestOverlaysSDWANTest1_FIPS2
]
class TestOverlaysSDWANTest1FIPS2(SystemVxoaOverlaysSDWANHighAvailabilityBondingPolicyTorture, FlowsHelpers, TestCase):
    """
    vxoa-4166:SDWAN HA Bonding Policy Torture Test 1
    author: ytan
    """

    def init_sps(self):
        self.spa = "fips2a-ec-xs"
        self.spb = "fips2b-ec-xl"
        self.skip_errors = True

    def init(self):
        self.tgs = createSpecificTgInfos(["tga", "tgb"])  # This name is from Components section
        self.wanemsessions = []

        #self.loss[0] is for wanem0, self.loss[1] is for wanem1,
        #self.loss[0][0] is for wanem0 eth1, self.loss[0][1] is for wanem0 eth2,
        #self.loss[1][0] is for wanem1 eth1, self.loss[1][1] is for wanem1 eth2,
        self.loss = [["", ""],
                     ["", ""]
                    ]
        self.expect_lost_ratio = 0

    def before(self):
        pass

    def restoreLabels(self):
        pass

    def add_Apply_Overlay(self):
        self.step.genStep("Delete all tunnels.")
        deleteTunnel(self.spsessions)

        self.step.genStep("Delete all route policies.")
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))

        self.step.genStep("Add acl on both appliances.")

        sp_version = getApplianceVersion(self.spsessions[0])
        self.step.genStep('Get spa version: %s' % sp_version)
        if sp_version == '8.0':
            for spsession in self.spsessions:
                spsession.execute('no access-list %s' % self.acl_name)
                spsession.execute("access-list sdwan_acl 10 permit protocol ip any-ipv4 any-ipv4")
        else:
            for spsession in self.spsessions:
                spsession.execute('no access-list %s' % self.acl_name)
                spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        self.step.genStep("Configure lables for interfaces in Deployment page on both appliances.")
        self.gmsrest.pushLabels()

        self.ol = genRandomChar("alphabet", 8)
        self.step.genStep(
            "Add a new overlay '%s' with Boost License set to %s and apply it to appliances." % (self.ol, self.isBoost))
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        data = {"name": self.ol, "match": {"acl": self.acl_name},
                'boostTraffic': self.isBoost,
                "overlayFallbackOption": 3,
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]], wan_labels[self.drive_data['wan_labels'][1]]],
                             "backup": []}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=3, loops=40, interval=20)
        self.step.genStep("Wait for 60 secs.")
        time.sleep(60)

    def send_Verify_Traffic_Ping(self, server_tg, client_tg):
        self.step.genStep('Send ping traffic from TG1 to TG2.')
        for i in range(10):
            pingAbort(client_tg)

            result = client_tg['tgsess'].execute_async("ping %s  -c 10000 -f -s 1400" % self.tb_para["tgb-eth1"])
            while True:
                result = client_tg['tgsess'].execute_completed()
                if result: break;
                time.sleep(1)
            # self.step.genInfo(result)

            self.step.genStep('Parse flow logs.')
            result_dict = self.__parsePingFlowLogs(result)
            self.step.genInfo(str(result_dict))
            if float(result_dict['lost_ratio']) > self.expect_lost_ratio:
                self.step.genInfo("Try again")
            else:
                pingAbort(client_tg)
                return
            pingAbort(client_tg)
        assert_true(False, "Try 10 times and failed.")

    def __parsePingFlowLogs(self, output):
        result = {}
        logs_lines = output.splitlines()
        for i, log_line in enumerate(logs_lines):
            if "packet loss" in log_line:
                #10000 packets transmitted, 10000 received, 0% packet loss, time 19206ms
                #10000 10000 0 19206
                number_array = re.findall("[-+]?\d+[\.]?\d*[eE]?[-+]?\d*", log_line)
                result['total_packet'] = number_array[0]
                result['lost_ratio'] = number_array[2]
                break
        return result


    def del_acl(self):
        self.step.genInfo("Fetching Acl's")
        url="acls/"
        #self.sps = [dict(ApMgmGlobals.getApplianceByIndex(self.spa)), dict(ApMgmGlobals.getApplianceByIndex(self.spb))]
        output1 = applianceGetBySp(url,self.sps[0])
        output2 = applianceGetBySp(url,self.sps[1])
        self.step.genInfo(output1)
        self.step.genInfo(output2)
        if len(output1)>=1:
            for key,val in list(output1.items()):
                tail_url=url+key
                self.step.genInfo("deleting acl : "+key)
                applianceRestDeleteBySp(tail_url, self.sps[0])
                time.sleep(10)
        if len(output2)>=1:
            for key,val in list(output1.items()):
                tail_url=url+key
                self.step.genInfo("deleting acl : " + key)
                applianceRestDeleteBySp(tail_url, self.sps[1])
                time.sleep(10)

    def tearDown(self):
        try:
            for wanemsess in self.wanemsessions:
                wanemsess.execute('rmmod kwanem')
            if len(self.tgs) > 0:
                pingAbort(self.tgs[0])
                clearAllTgInfos(self.tgs)
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            time.sleep(60)
            self.del_acl()
            #resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def test_OverlaysSDWANTest1FIPS2(self):
        self.systemVxoaOverlaysSDWANHighAvailabilityBondingPolicyTorture()



