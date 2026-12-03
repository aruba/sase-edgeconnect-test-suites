import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_overlay_down_action_changed
]
class TestFlowReclassificationWorksWithOverlayDownActionChanged(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-28240: Change overlay down action on overlay definition, verify reclassification.
    author: yye
    """
    # 'init' method to initialize variable
    def init(self):
        #priority,10,30,5,default,20000
        if compareApplianceVersion(self.spsessions[0],"8.2.0"):
            self.priority1 = self.drive_data['priority'][8]
        else:
            self.priority1 = self.drive_data['priority'][4]

        if compareApplianceVersion(self.spsessions[0],"8.3.0"):
            self.priority2 = self.drive_data['priority'][8]
        else:
            self.priority2 = self.drive_data['priority'][4]

        #protocol,tcp,udp,icmp
        self.protocol = self.drive_data['protocol'][1]
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.ol = genRandomChar("alphabet", 8)
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
       #destination,pass-through,pass-through-unshaped,drop,auto-optimize
        self.down_action1 = 'pass-through'
        self.down_action4 = 'passthrough'
        self.down_action2 = 'policy drop'
        self.down_action_tunnel1 = self.drive_data['tunnel'][0]
        self.overlay_flag = 'yes'
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        deleteTunnel(self.spsessions)
        self.gmsrest.renameInterfaceLabels(["MPLS1", "INET1", "LTE", "Voice", "Data", "MPLS2", "INET2"])
        self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))


    def before(self):
        self.step.genStep("Add a new overlay '%s' with down action set to '%s' and apply it to appliances." % (self.ol, self.down_action1))
        data = {"name": self.ol, "match": {"interfaceLabel": self.lan_labels[self.drive_data['lan_labels'][0]]},"overlayFallbackOption": "1" ,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],"backup": []}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genInfo("Verify overlay(count:1)/underlay(count:1) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=2)

        self.step.genInfo("Verify route policies with priority %s, Fallback value set as '%s' are applied by overlay." % (self.priority1,self.down_action1))
        result=self.spsessions[0].execute("show route-map map1 %s" % self.priority1)
        assert_true('%s overlay' % self.ol in result)
        act_down_action = re.findall(r'Down Action:\s+(\S+)', result)[0]
        #assert_equal(act_down_action, self.down_action1)
        assert_true (self.down_action1 in act_down_action.lower() or self.down_action4 in act_down_action.lower())
        #assert_true('Policy drop' in act_down_action or 'Policy Drop' in act_down_action)

        self.step.genInfo("Get overlay tunnel id.")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        if self.tb_para['testbed_type'] == "hardware":
            hostname = self.sps[1]['name']
        else:
            hostname = self.sps[1]['name'].upper()
        self.ol_tunnel = "to_%s_%s" % (hostname, self.ol)
        pri_udl_tunnel = "to_%s_%s-%s" % (hostname, self.drive_data['wan_labels'][0], self.drive_data['wan_labels'][0])
        result = self.spsessions[0].execute("show tunnel %s" % self.ol_tunnel )
        self.ol_tunnel_id = re.findall(r'%s\((.*?)\)' % self.ol_tunnel , result)[0]
        self.pri_udl_tunnel_id = re.findall(r'%s\((.*?)\)' % pri_udl_tunnel, result)[0]

    def configRoutePolicies(self, protocol,destination,priority):
        pass

    def verifyFlowsBeforeReclassfication(self,loop=5):
        flag = False
        for i in range(loop):
            self.step.genInfo('Loop [%s]----Verify flow is matched with the new overlay. Check the priority of route policy in use should be %s and Outbound tunnel should be %s' % ((i),self.priority1,self.down_action1))
            details = self.getFlowDetailRest(val= self.port[0])['General']
            self.step.genInfo('Excepted priority: %s, Outbound Tunnel is overlay tunnle: %s or %s. Actual priority: %s,Outbound Tunnel: %s' %(self.priority1,self.ol_tunnel_id,self.ol_tunnel,details['Route']['Priority in Map'],details['Route']['Tx Action']))
            if self.priority1 == details['Route']['Priority in Map'] and details['Route']['Tx Action'] in (self.ol_tunnel_id,self.ol_tunnel):
                flag=True
                break
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        self.step.genInfo('The Flow ID is %s' % details['Stats']['Flow ID'])
        return details['Stats']['Flow ID']

    def updateRoutePolicies(self):
        self.step.genStep('Admin down overlay tunnel(primary underlay tunnel). %s' % self.pri_udl_tunnel_id)
        self.spsessions[0].execute("interface tunnel %s admin down" % self.pri_udl_tunnel_id)
        self.verifyTunnelsUpCount(self.spsessions, max_tun=0)

    def verifyFlowsReclassficationWorks(self, flowID, loop=15):
        periodValue=int(self.periodValue)
        self.step.genInfo('waiting for sleep: %ss and then check the result' % periodValue)
        time.sleep(periodValue)
        flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details = self.getFlowDetailRest(val=self.port[0])['General']
            if compareApplianceVersion(self.spsessions[0], "8.2.0"):
                self.step.genInfo('Excepted Route Policy priority: %s, Outbound Tunnel: %s. Actual Route policy priority: %s,Outbound Tunnel: %s' % (
                    self.priority2, self.down_action_tunnel1, details['Route']['Priority in Map'],
                    details['Route']['Tx Action']))
                if self.priority2 == details['Route']['Priority in Map'] and 'through' in details['Route']['Tx Action']:
                    flag = True
                    break
            else:
                self.step.genInfo(
                    'Excepted Route Policy priority: %s, Outbound Tunnel: %s. Actual Route policy priority: %s,Outbound Tunnel: %s' % (
                    self.priority1, self.down_action_tunnel1, details['Route']['Priority in Map'],
                    details['Route']['Tx Action']))
                if self.priority1 == details['Route']['Priority in Map'] and details['Route'][
                    'Tx Action'] == self.down_action1:
                    flag = True
                    break

            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        if self.beyond9600:
            self.step.genInfo("disabling flowID verification as Flow ID will update as per VXOA-83776")
        else:
            assert_equal(flowID,details['Stats']['Flow ID'])

    def after(self):
        self.step.genStep("Change down action from %s to %s" % (self.down_action1,self.down_action2))
        data = {"overlayFallbackOption": "3","internetPolicy":{}}
        self.step.genInfo('update overlay data is %s' % data)
        self.gmsrest.updateOverlay(self.ol_id, data)
        self.step.genInfo('waiting for sleep: 10s')
        time.sleep(10)

        loop = 15
        flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details = self.getFlowDetailRest(val= self.port[0])['General']
            if compareApplianceVersion(self.spsessions[0], "8.2.0"):
                self.step.genInfo('Excepted Route policy priority: %s, Outbound Tunnel: %s. Actual Route policy priority: %s,Outbound Tunnel: %s' % (
                    self.priority2, self.down_action2, details['Route']['Priority in Map'],
                    details['Route']['Tx Action']))
                if self.priority2 == details['Route']['Priority in Map'] and ((details['Route'][
                    'Tx Action']).lower() == (self.down_action2).lower()) :
                    flag = True
                    break
            else:
                self.step.genInfo('Excepted Route policy priority: %s, Outbound Tunnel: %s. Actual Route policy priority: %s,Outbound Tunnel: %s' % (
                    self.priority1, self.down_action2, details['Route']['Priority in Map'],
                    details['Route']['Tx Action']))
                if self.priority1 == details['Route']['Priority in Map'] and details['Route'][
                    'Tx Action'] == self.down_action2:
                    flag = True
                    break

            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        if self.beyond9600:
            self.step.genInfo("disabling flowID verification as Flow ID will update as per VXOA-83776")
        else:
            assert_equal(flowID,details['Stats']['Flow ID'])
    def test_FlowReclassificationWorksWithOverlayDownActionChanged(self):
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
        3. Verify route policy with priority 20000 is created by overlay and its Fallback value is "pass-through".
        4. Generate traffic(Non TCP accelerated flows): UDP
            tga->tgb tga.eth0(which connects Voice interface)
        5. Verify flow is matched for the new overlay.
            - Check the details of this flow via rest url, the priority of Route policy in use should be "20000" and the outbound tunnel should be overlay tunnel(e.g. bondedTunnel_1).
        6. Admin down the primary underlay tunnel: interface tunnel tunnel_1 admin down
        7. Verify the priority of route policy in use after Flows Reclassification should be '20000' and Outbound tunnel should be the tunnel which set for 'Overlay Down Action':pass-through
        8. Change down action from 'pass-through' to 'drop'.
        9. Verify the priority of route policy in use after Flows Reclassification should be '20000' and Outbound tunnel should be the tunnel which set for 'Overlay Down Action':Policy drop
        """
        self.systemVxoaAutoFlowReclassificationTemp()

    def tearDown_Case(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        resetTunnel(self.spsessions, self.sps)
