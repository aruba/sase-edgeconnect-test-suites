import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.systemtest_vxoa_flowreclassify_min_reg,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_overlay_shaping_traffic_class_changed
]
class TestFlowReclassificationWorksWithOverlayShapingTrafficClassChanged(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-28238: Change shaping traffic class on overlay definition, verify reclassification.
    author: yye
    """
    # 'init' method to initialize variable
    def init(self):
        #priority,10,30,5,default,20000
        if compareApplianceVersion(self.spsessions[0], "8.2.0"):
            self.priority1 = self.drive_data['priority'][8]
            self.priority2 = self.drive_data['priority'][4]

        else:
            self.priority1 = self.drive_data['priority'][4]

        #protocol,tcp,udp,icmp
        self.protocol = self.drive_data['protocol'][1]
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.tc1 ='1'
        self.tc2 = '2'
        self.overlay_flag = 'yes'
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        deleteTunnel(self.spsessions)
        self.sp_version = getApplianceVersion(self.spsessions[0], "first_3d_int")

    def before(self):
        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' with shaping traffic class set as '%s' and apply it to appliances." % (ol, self.tc1))
        data = {"name": ol, "match": {"interfaceLabel": self.lan_labels[self.drive_data['lan_labels'][0]]}, "trafficClass": self.tc1,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [self.wan_labels[self.drive_data['wan_labels'][1]]]}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genInfo("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)

        self.step.genInfo("Verify QoS policies with priority %s are applied by overlay and the traffic class is %s." % (self.priority1,self.tc1))
        result=self.spsessions[0].execute("show qos-map map1 %s" % self.priority1)
        act_tc = re.findall(r'Traffic Class.*?(\d+)', result)[0]
        assert_equal(act_tc, self.tc1)
        assert_true('%s overlay' % ol in result)

    def configRoutePolicies(self, protocol,destination,priority):
        pass

    def verifyFlowsBeforeReclassfication(self,loop=5):
        flag = False
        for i in range(loop):
            self.step.genInfo('Loop [%s]----Verify flow is matched with the new overlay. Check the priority of qos policy in use should be %s and traffic class should be %s' % ((i),self.priority1,self.tc1))
            details = self.getFlowDetailRest(val= self.port[0])['General']
            if self.sp_version>=820:
                self.step.genInfo('Excepted priority: %s, traffic class: %s. Actual priority: %s,traffic class: %s' %(self.priority2,self.tc1,details['QoS']['Priority in Map'],details['QoS']['Traffic Class Configured']))
                if self.priority2 == details['QoS']['Priority in Map'] and details['QoS']['Traffic Class Configured'] == self.tc1:
                    flag=True
                    break
            elif (self.sp_version > 814 and self.sp_version<820) or self.sp_version == 0:
                self.step.genInfo('Excepted priority: %s, traffic class: %s. Actual priority: %s,traffic class: %s' %(self.priority1,self.tc1,details['QoS']['Priority in Map'],details['QoS']['Traffic Class Configured']))
                if self.priority1 == details['QoS']['Priority in Map'] and details['QoS']['Traffic Class Configured'] == self.tc1:
                    flag=True
                    break
            else:
                self.step.genInfo('Excepted priority: %s, traffic class: %s. Actual priority: %s,traffic class: %s' %(self.priority1,self.tc1,details['QoS']['Priority in Map'],details['QoS']['Traffic Class']))
                if self.priority1 == details['QoS']['Priority in Map'] and details['QoS']['Traffic Class'] == self.tc1:
                    flag=True
                    break
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        self.step.genInfo('The Flow ID is %s' % details['Stats']['Flow ID'])
        return details['Stats']['Flow ID']

    def updateRoutePolicies(self):
        self.step.genStep("Change Traffic Access from %s to %s" % (self.tc1,self.tc2))
        data = {"trafficClass": self.tc2,"internetPolicy":{}}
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
            details = self.getFlowDetailRest(val= self.port[0])['General']
            if self.sp_version>=820:
                self.step.genInfo('Excepted priority: %s, traffic class: %s. Actual priority: %s,traffic class: %s' %(self.priority2,self.tc2,details['QoS']['Priority in Map'],details['QoS']['Traffic Class Configured']))
                if self.priority2== details['QoS']['Priority in Map'] and details['QoS']['Traffic Class Configured'] == self.tc2:
                    flag=True
                    break
            elif (self.sp_version > 814 and self.sp_version<820) or self.sp_version == 0:
                self.step.genInfo('Excepted priority: %s, traffic class: %s. Actual priority: %s,traffic class: %s' %(self.priority1,self.tc2,details['QoS']['Priority in Map'],details['QoS']['Traffic Class Configured']))
                if self.priority1 == details['QoS']['Priority in Map'] and details['QoS']['Traffic Class Configured'] == self.tc2:
                    flag=True
                    break
            else:
                self.step.genInfo('Excepted priority: %s, traffic class: %s. Actual priority: %s,traffic class: %s' %(self.priority1,self.tc2,details['QoS']['Priority in Map'],details['QoS']['Traffic Class']))
                if self.priority1 == details['QoS']['Priority in Map'] and details['QoS']['Traffic Class'] == self.tc2:
                    flag=True
                    break
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        assert_equal(flowID,details['Stats']['Flow ID'])

    def test_FlowReclassificationWorksWithOverlayShapingTrafficClassChanged(self):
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
            - Select value "Pass Through" for "Overlay Down Action"
        2. Apply this overlay to both appliances, wait for a few seconds for overlay settings ready.
        3. Verify QoS Policies with priority 20000 are generated automatically.
        4. Generate traffic(Non TCP accelerated flows):UDP - from tga-tgb(which connects Voice interface)
        5. Verify flow is matched for the new overlay: The priority of QoS policy in use should be "20000".
        6. Change shaping traffic class from '1' to '2' on Orchestrator.
        7. Verify the flow's Qos priority in map after Flows Reclassification is: '20000' and traffic class is '2'.
        """
        self.systemVxoaAutoFlowReclassificationTemp()

    def tearDown_Case(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        resetTunnel(self.spsessions, self.sps)