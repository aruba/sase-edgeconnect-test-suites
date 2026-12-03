import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.systemtest_vxoa_flowreclassify_min_reg,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_overlay_change_traffic_access_policy_to_use_acl
]
class TestFlowReclassificationWorksWithOverlayChangeTrafficAccessPolicyToUseAcl(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-28215: Change Traffic Access Policy to use ACL on overlay definition on Orchestrator, verify flow gets reclassified.
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        #priority,10,30,5,default,20000
        self.priority1 = self.drive_data['priority'][8]

        if compareApplianceVersion(self.spsessions[0],"8.2.0"):
            self.priority2 = self.drive_data['priority'][8]
            self.priority3 = self.drive_data['priority'][9]
        else:
            self.priority2 = self.drive_data['priority'][4]
            self.priority3 = self.drive_data['priority'][7]

        #protocol,tcp,udp,icmp
        self.protocol = self.drive_data['protocol'][2]
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.acl_name = genRandomChar("alphabet", 8)
        self.overlay_flag = 'yes'
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        deleteTunnel(self.spsessions)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.ips = [self.tb_para['TG1_DPIP'], self.tb_para['TG2_DPIP']]
        self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))

    def __deleteAllACLPolicies(self):
        self.step.genInfo('Delete ACL policy on SPA:')
        response = self.spsessions[0].execute("show access-list")
        acl = re.findall(r'ACL (.*) configuration', response)
        list(map(lambda x: self.spsessions[0].execute("no access-list %s" % x), acl))

    def __configACLPolicy(self):
        self.__deleteAllACLPolicies()
        self.step.genStep("Add a ACL %s, set protocol with %s" % (self.acl_name,self.protocol))
        for sess in self.spsessions:
            sess.execute('access-list %s 10 permit matchstr protocol:%s' % (self.acl_name,self.protocol))
        time.sleep(3)

    def before(self):
        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' with traffic access policy(lan port) set as '%s' and apply it to appliances." % (ol, self.drive_data['lan_labels'][1]))
        data = {"name": ol, "match": {"interfaceLabel": self.lan_labels[self.drive_data['lan_labels'][0]]},
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [self.wan_labels[self.drive_data['wan_labels'][1]]]}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genInfo("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        #self.step.genStep("Wait for 60 secs.")
        #time.sleep(60)

        if compareApplianceVersion(self.spsessions[0],"8.2.0"):
            self.step.genInfo("Verify route policies with priority 20001 are applied by overlay.")
        else:
            self.step.genInfo("Verify route policies with priority 20000 are applied by overlay.")

        result=self.spsessions[0].execute("show route-map map1 %s" % self.priority2)
        assert_true('%s overlay' % ol in result)

    def configRoutePolicies(self, protocol,destination,priority):
        pass

    def verifyFlowsBeforeReclassfication(self,loop=5):
        flag = False
        for i in range(loop):
            self.step.genInfo('Loop [%s]----Verify flow doesn\'t matched with the new overlay. Check the priority of route policy in use should be %s' % ((i),self.priority1))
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
        self.__configACLPolicy()
        self.step.genStep("Change Traffic Access Policy to use ACL on GMS")
        data = {"match": {"acl": self.acl_name}}
        self.step.genInfo('update overlay data is %s' % data)
        self.gmsrest.updateOverlay(self.ol_id, data)
        self.step.genInfo('waiting for sleep: 10s')
        time.sleep(10)

    def verifyFlowsReclassficationWorks(self, flowID, loop=15):
        periodValue=int(self.periodValue)
        self.step.genInfo('waiting for sleep: %ss and then check the result' % periodValue)
        time.sleep(periodValue)
        flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details = self.getFlowDetailRestByIPOthers(col=17, val=self.port[0], ips=self.ips, other_app="no")['General']
            if 'Priority in Map (ACL)' in list(details['Route'].keys()):
                self.step.genInfo('Excepted priority: %s. Actual priority: %s' % (self.priority3, details['Route']['Priority in Map (ACL)']))
                if self.priority3 == details['Route']['Priority in Map (ACL)']:
                    flag = True
                    break
            else:
                self.step.genInfo('Excepted priority: %s. Actual priority: %s' % (self.priority2, details['Route']['Priority in Map']))
                if self.priority2 == details['Route']['Priority in Map']:
                    flag = True
                    break

            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        if self.beyond9600:
            self.step.genInfo("disabling flowID verification as Flow ID will update as per VXOA-83776")
        else:
            assert_equal(flowID,details['Stats']['Flow ID'])

    def test_FlowReclassificationWorksWithOverlayChangeTrafficAccessPolicyToUseAcl(self):
        """
        Preconditions:
        1. Configure lables for interfaces in Deployment page on both appliances  like below:
            lan0 label: Voice       wan0 label: MPLS
            lan1 lable: Data        wan1 label: Internet
        Steps:
        1. Add a new overlay in GMS:
            - Select value "Data" from "Traffic on this LAN Port"
            - Check option "MPLS" for "WAN primary port"
            - Check option "Internet" for "WAN backup port"
        2. Apply this overlay to both appliances, wait for a few seconds for overlay settings ready.
        3. Verify Route Policies with priority 20000 are generated automatically.
        4. Generate traffic(Non TCP accelerated flows):from tga-tgb:ping tgb.eth0(which connects Voice interface)
        5. Verify flow doesn't match with the new overlay: The priority of route policy in use should be "default".
        6. Add a new ACL(rule) on both appliances, especially, set permit matchstr protocol:icmp
        7. Change Traffic Access Policy to use the ACL on GMS.
        8. Verify the flow's priority in map after Flows Reclassification is: '20000'.
        """
        self.systemVxoaAutoFlowReclassificationTemp()


    def tearDown_Case(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.__deleteAllACLPolicies()
        resetTunnel(self.spsessions, self.sps)
