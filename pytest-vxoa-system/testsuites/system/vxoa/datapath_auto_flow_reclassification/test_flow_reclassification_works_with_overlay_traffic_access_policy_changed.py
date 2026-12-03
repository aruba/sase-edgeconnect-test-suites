import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.systemtest_vxoa_flowreclassify_min_reg,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_overlay_traffic_access_policy_changed
]
class TestFlowReclassificationWorksWithOverlayTrafficAccessPolicyChanged(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-28214: Change Traffic Access Policy on overlay definition page on Orchestrator, verify flow gets reclassified.
    author: yye

    # Changing Priority2 from "20001" to "default" after confirming with Rupak sahu about the behaviour.
    * When first packet comes it would be unaware of the overlay it belongs to & so hits the 20001 Rule in Route policy.
    * Later Route policy evaluation dooes not happen & entire flow hits the rule 20001
    * On changing the access policy , REclassification occures
    * During Reclassification Overlay ID info is cleared & packet comes freshly so again 20001 rule is hit & it furthur continues.
    * So there is no possiblity to hit Rule 20000 hence changing the testcase.
    """

    # 'init' method to initialize variable
    def init(self):
        #priority,10,30,5,default,20000
        if compareApplianceVersion(self.spsessions[0], "8.3.0"):
            self.priority1 = self.drive_data['priority'][8]
            self.priority2 = self.drive_data['priority'][3]
        elif compareApplianceVersion(self.spsessions[0], "8.2.0"):
            self.priority1 = self.drive_data['priority'][8]
            self.priority2 = self.drive_data['priority'][4]
        else:
            self.priority1 = self.drive_data['priority'][4]
            self.priority2 = self.drive_data['priority'][3]

        #protocol,tcp,udp,icmp
        self.protocol = self.drive_data['protocol'][2]
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.overlay_flag = 'yes'
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        deleteTunnel(self.spsessions)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.ips = [self.tb_para['TG1_DPIP'], self.tb_para['TG2_DPIP']]
        self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))

    def before(self):
        ol = genRandomChar("alphabet", 8)
        self.step.genStep(
            "Add a new overlay '%s' with traffic access policy(lan port) set as '%s' and apply it to appliances." % (ol, self.drive_data['lan_labels'][0]))
        data = {"name": ol, "match": {"interfaceLabel": self.lan_labels[self.drive_data['lan_labels'][0]]},
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [self.wan_labels[self.drive_data['wan_labels'][1]]]}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genInfo("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)

        self.step.genInfo("Verify route policies with priority 20000 are applied by overlay.")
        result=self.spsessions[0].execute("show route-map map1 %s" % self.priority1)
        assert_true('%s overlay' % ol in result)

    def configRoutePolicies(self, protocol,destination,priority):
        pass

    def verifyFlowsBeforeReclassfication(self,loop=5):
        flag = False
        for i in range(loop):
            self.step.genInfo('Loop [%s]----Verify flow is matched with the new overlay. Check the priority of route policy in use should be %s' % ((i),self.priority1))
            details = self.getFlowDetailRestByIPOthers(col=17, val=self.port[0], ips=self.ips, other_app="no")['General']
            self.step.genInfo('Excepted priority: %s. Actual priority: %s' %(self.priority1,details['Route']['Priority in Map']))
            if self.priority1 == details['Route']['Priority in Map']:
                flag=True
                break
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        self.step.genInfo('The Flow ID is %s' % details['Stats']['Flow ID'])
        return details['Stats']['Flow ID']

    def updateRoutePolicies(self):
        self.step.genStep("Change Traffic Access Policy:Match Traffic from 'Voice' to 'Data' on GMS")
        data = {"match": {"interfaceLabel": self.lan_labels[self.drive_data['lan_labels'][1]]},
                "internetPolicy":{"policyList": ["backhaul_via_overlay"], "localBreakout": {"primary": [], "backup": []}},
        "overlayFallbackOption": 1}
        self.step.genInfo('update overlay data is %s' % data)
        self.gmsrest.updateOverlay(self.ol_id, data)
        self.step.genInfo('waiting for sleep: 10s')
        time.sleep(10)

    def verifyFlowsReclassficationWorks(self, flowID, loop=10):
        periodValue=int(self.periodValue)
        self.step.genInfo('waiting for sleep: %ss and then check the result' % periodValue)
        time.sleep(periodValue)
        flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details = self.getFlowDetailRestByIPOthers(col=17, val=self.port[0], ips=self.ips, other_app="no")['General']
            self.step.genInfo('Excepted priority: %s. Actual priority: %s' %(self.priority2,details['Route']['Priority in Map']))
            if self.priority2 == details['Route']['Priority in Map']:
                flag=True
                break
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        if self.beyond9600:
            self.step.genInfo("disabling flowID verification as Flow ID will update as per VXOA-83776")
        else:
            assert_equal(flowID,details['Stats']['Flow ID'])

    def test_FlowReclassificationWorksWithOverlayTrafficAccessPolicyChanged(self):
        """
        Preconditions:
        1. Configure lables for interfaces in Deployment page on both appliances  like below:
            lan0 label: Voice       wan0 label: MPLS
            lan1 lable: Data        wan1 label: Internet
        Steps:
        1. Add a new overlay in GMS:
            - Select value "Voice" from "Traffic on this LAN Port"
            - Check option "MPLS" for "WAN primary port"
            - Check option "Internet" for "WAN backup port"
        2. Apply this overlay to both appliances, wait for a few seconds for overlay settings ready.
        3. Verify Route Policies with priority 20000 are generated automatically.
        4. Generate traffic(Non TCP accelerated flows):from tga-tgb:ping tgb.eth0(which connects Voice interface)
        5. Verify flow is matched for the new overlay: The priority of route policy in use should be "20000".
        6. Change Traffic Access Policy:Match Traffic from 'Voice' to 'Data' on Orchestrator.
        7. Verify the flow's priority in map after Flows Reclassification is: 'default'.
        """
        self.systemVxoaAutoFlowReclassificationTemp()

    def tearDown_Case(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        resetTunnel(self.spsessions, self.sps)