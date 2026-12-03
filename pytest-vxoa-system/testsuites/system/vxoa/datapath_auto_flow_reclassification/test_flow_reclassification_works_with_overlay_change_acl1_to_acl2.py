import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_overlay_change_acl1_to_acl2
]
class TestFlowReclassificationWorksWithOverlayChangeAcl1ToAcl2(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    vxoa-39846:ACL on overlay definition on Orchestrator, verify flow gets reclassified.
    author: wwei
    """
    def init(self):
        #priority,10,30,5,default,20000
        self.priority1 = self.drive_data['priority'][0]
        #aclname,acl5001,acl5003
        self.acl_name=self.drive_data['acl_name'][0]
        self.acl_name2=self.drive_data['acl_name'][1]
        self.port_ol1=self.drive_data['port_acl'][0]
        self.port_ol2=self.drive_data['port_acl'][1]
        #tx_action, to_AUTO3 - VXB_ol1, to_AUTO3 - VXB_ol2
        hostname = re.findall(r'Hostname: (\S*)', self.spsessions[1].execute("show hosts"))[0]
        self.tx_action="to_%s_ol1" % hostname.upper()
        self.tx_action2="to_%s_ol2" % hostname.upper()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        if self.tb_para['testbed_type'] == "hardware":
            self.tx_action = "to_%s_ol1" % hostname
            self.tx_action2 = "to_%s_ol2" % hostname

        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        deleteTunnel(self.spsessions)

    def __deleteAllACLPolicies(self):
        self.step.genInfo('Delete ACL policy on SPA:')
        response = self.spsessions[0].execute("show access-list")
        acl = re.findall(r'ACL (.*) configuration', response)
        list(map(lambda x: self.spsessions[0].execute("no access-list %s" % x), acl))
        self.step.genInfo('Delete ACL policy on SPB:')
        response = self.spsessions[1].execute("show access-list")
        acl = re.findall(r'ACL (.*) configuration', response)
        list(map(lambda x: self.spsessions[1].execute("no access-list %s" % x), acl))

    def changeAclOfOverlay(self,id_1,data):
        self.gmsrest.updateOverlay(id_1,data)


    def verifyFlowsBeforeReclassfication(self, loop=10,tx_action='',tunnel_alias=''):
        flag = False
        for i in range(loop):
            self.step.genInfo(
                'Loop [%s]----Verify flow. Check the Tx Action of flows should be %s' % ((i),tx_action))
            details = self.getFlowDetailRest(val='5001')['General']
            self.step.genInfo(
                'Excepted Tx Action: %s. Actual Tx Action: %s' % (tx_action,details['Route']['Tx Action']))
            if details['Route']['Tx Action']==tx_action or details['Route']['Tx Action']==tunnel_alias:
                flag = True
                break
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        self.step.genInfo('The Flow ID is %s' % details['Stats']['Flow ID'])
        return details['Stats']['Flow ID']


    def verifyFlowsReclassficationWorks(self, flowID, loop=10,tx_action='',tunnel_alias=''):
        flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details = self.getFlowDetailRest(val='5001')['General']
            self.step.genInfo('Excepted Tx Action: %s. Actual Tx Action: %s' %(tx_action,details['Route']['Tx Action']))
            if details['Route']['Tx Action']==tx_action or details['Route']['Tx Action']==tunnel_alias:
                flag=True
                break
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(3)
        assert_true(flag)
        assert_equal(flowID,details['Stats']['Flow ID'])

    def sendTraffic(self):
        self.step.genStep('Generate Traffic:')
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0],ports=["5001"],duration=3600)


    def test_flow_reclassification_works_with_overlay_change_acl1_to_acl2(self):
        configLocalSubnetsSharing(self.spsessions[0])
        configLocalSubnetsSharing(self.spsessions[1])
        self.spsessions[0].execute("active-flows reset-all")
        self.spsessions[1].execute("active-flows reset-all")
        time.sleep(3)
        self.spsessions[0].execute("access-list %s 10 permit matchstr either_port:%s" % (self.acl_name,self.port_ol1))
        self.spsessions[0].execute("access-list %s 10 permit matchstr either_port:%s" % (self.acl_name2,self.port_ol2))
        self.spsessions[0].execute("write memory")
        self.spsessions[1].execute("access-list %s 10 permit matchstr either_port:%s" % (self.acl_name,self.port_ol1))
        self.spsessions[1].execute("access-list %s 10 permit matchstr either_port:%s" % (self.acl_name2,self.port_ol2))
        self.spsessions[1].execute("write memory")
        data1 = {"name": "ol1", "match": {"acl":self.acl_name},
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [self.wan_labels[self.drive_data['wan_labels'][1]]]}}
        self.ol_id = self.gmsrest.addOverlay(data1)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        data2 = {"name": "ol2", "match": {"acl":self.acl_name2},
                 "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                              "backup": [self.wan_labels[self.drive_data['wan_labels'][1]]]}}
        self.ol_id2 = self.gmsrest.addOverlay(data2)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id2)

        self.step.genStep('Verify Auto Flow Re-Classify is 60 seconds on system page on appliance.')
        curData = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        test_value=curData['autoReclassifyValues']
        assert_equal(test_value,60)

        self.sendTraffic()
        self.step.genStep('Check the original setting of the flow:')
        self.flowID = self.verifyFlowsBeforeReclassfication(tx_action=self.tx_action,tunnel_alias='bondedTunnel_1')


        if compareApplianceVersion(self.spsessions[0],'8.2.0'):
            self.step.genInfo('change acl of overlay,ol1 with acl5003,ol2 with acl5001:')
            self.changeAclOfOverlay(self.ol_id, {"match": {"acl": "acl5003"},"internetPolicy":{"policyList": [
                        "backhaul_via_overlay"
                    ]}})
            self.changeAclOfOverlay(self.ol_id2, {"match": {"acl": "acl5001"},"internetPolicy":{"policyList": [
                        "backhaul_via_overlay"
                    ]}})
            time.sleep(60)
            self.verifyFlowsReclassficationWorks(flowID=self.flowID, tx_action=self.tx_action2,tunnel_alias='bondedTunnel_1')

            self.step.genInfo('change acl of overlay,ol1 with acl5001,ol2 with acl5003:')
            self.changeAclOfOverlay(self.ol_id, {"match": {"acl": "acl5001"},"internetPolicy":{"policyList": [
                        "backhaul_via_overlay"
                    ]}})
            self.changeAclOfOverlay(self.ol_id2, {"match": {"acl": "acl5003"},"internetPolicy":{"policyList": [
                        "backhaul_via_overlay"
                    ]}})
            time.sleep(60)
            self.verifyFlowsReclassficationWorks(flowID=self.flowID, tx_action=self.tx_action,tunnel_alias='bondedTunnel_1')
        else:
            self.step.genInfo('change acl of overlay,ol1 with acl5003,ol2 with acl5001:')
            self.changeAclOfOverlay(self.ol_id, {"match": {"acl": "acl5003"},"internetPolicy":{"policyList": [
                        "backhaul_via_overlay"
                    ]}})
            self.changeAclOfOverlay(self.ol_id2, {"match": {"acl": "acl5001"},"internetPolicy":{"policyList": [
                        "backhaul_via_overlay"
                    ]}})
            time.sleep(60)
            self.verifyFlowsReclassficationWorks(flowID=self.flowID, tx_action=self.tx_action2,tunnel_alias='bondedTunnel_2')

            self.step.genInfo('change acl of overlay,ol1 with acl5001,ol2 with acl5003:')
            self.changeAclOfOverlay(self.ol_id, {"match": {"acl": "acl5001"},"internetPolicy":{"policyList": [
                        "backhaul_via_overlay"
                    ]}})
            self.changeAclOfOverlay(self.ol_id2, {"match": {"acl": "acl5003"},"internetPolicy":{"policyList": [
                        "backhaul_via_overlay"
                    ]}})
            time.sleep(60)
            self.verifyFlowsReclassficationWorks(flowID=self.flowID, tx_action=self.tx_action,tunnel_alias='bondedTunnel_1')





    def tearDown_Case(self):
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.__deleteAllACLPolicies()
        resetTunnel(self.spsessions, self.sps)
