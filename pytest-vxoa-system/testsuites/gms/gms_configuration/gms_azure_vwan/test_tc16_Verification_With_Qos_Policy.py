import pytest
from api.common.gmsrestsession import *
from api.common.gms_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.gms_azure_vwan,
    pytest.mark.test_tc16_Verification_with_qos_policy
]
class TestVerificationWithQosPolicy(GmsAzureTemp,FlowsHelpers,unittest.TestCase):
        """
        VXOA-56465: Verify Test case 2 verifications with QoS policies
        author: srajappa
        """
        #
        def __verifyFlow(self, pri, tc, lan, wan):
            self.step.genStep('Verify flow table is empty.')
            self.spsessions2.execute("active-flows reset-all")
            self.step.genStep('Send tcp traffic and verify flow is displayed.')
            out=self.SendIperf(server=self.tgs2[0]['tgsess'],client=self.tgs[0]['tgsess'],server_ip=self.tg2_eth1_ip,protocol="tcp",port=self.port[0])
            #logger.info(out)
            self.step.genStep(
                'Check flow detail, verify the flow is using the rule with priority "%s", Traffic Class is "%s", LAN DSCP is "%s", WAN DSCP is "%s".' % (
                pri, tc, lan, wan))
            time.sleep(10)
            detail = self.GetFlow(self.netpk2, src=self.tg1_eth1_ip, dst=self.tg2_eth1_ip,
                                                       protocol="tcp",port=str(self.port)[0])
            detail=detail[0]["General"]['QoS']
            #logger.info(detail)
            #logger.info("Expected:"+str(pri)+"Actual:"+str(detail[1]['Priority in Map']))
            self.assertEqual(detail[1]['Priority in Map'], pri)
            #logger.info("Expected:" + str(tc) + "Actual:" + str(detail[2]['Traffic Class Configured']))
            self.assertEqual(detail[2]['Traffic Class Configured'], int(tc))
            #logger.info("Expected:" + str(lan) + "Actual:" + str(detail[3]['LAN DSCP Configured']))
            self.assertEqual(detail[3]['LAN DSCP Configured'], lan)
            #logger.info("Expected:" + str(wan) + "Actual:" + str(detail[4]['WAN DSCP Configured']))
            self.assertEqual(detail[4]['WAN DSCP Configured'], wan)
            self.step.genStep('Stop traffic.')
            abortSendTrafficsByIperf(self.tgs2[0],self.tgs[0])

        def test_VerificationWithQosPolicy(self):
            self.port = self.drive_data['port']
            pri = self.drive_data['priority']
            tc = self.drive_data['tc']
            dscp = self.drive_data['dscp']
            self.default_qos = applianceGetBySp(RestURL.QOS_MAPS, self.sps[1])
            #logger.info(self.default_qos)
            # Add Rule with priority 10, set action as traffic class 2 - interactive, the rest default.
            # Add another Rule with priority 20, source and destination subnets, set action as traffic class 1 - default, LAN DSCP af11, WAN DSCP af12.
            self.step.genStep('Go to QoS Policies page and clear the table.')
            deleteQoSPolicies(self.spsessions2)
            self.step.genStep('Add rule with Priority "%s", Traffic Class "%s", the rest default.' % (pri[0], tc[0]))
            self.spsessions2.execute("qos-map map1 %s match protocol ip any any" % pri[0])
            self.spsessions2.execute("qos-map map1 %s set traffic-class %s" % (pri[0], tc[0]))
            self.step.genStep('Add another rule with Priority "%s", Traffic Class "%s", LAN QoS "%s", WAN QoS "%s".' % (
            pri[1], tc[0], dscp[0], dscp[1]))
            self.spsessions2.execute("qos-map map1 %s match protocol ip any any" % pri[1])
            self.spsessions2.execute(
                "qos-map map1 %s set traffic-class %s lan-qos %s wan-qos %s" % (pri[1], tc[0], dscp[0], dscp[1]))
            # Go to Webui, Monitoring -> Current Flows (detailed).
            # Find the QoS policy priority, verify it is priority 10, and traffic class is 3.
            time.sleep(20)
            self.__verifyFlow(int(pri[0]), tc[0], dscp[2], dscp[2])
            # Change the first rule's prioritiy from 10 to 30.
            self.step.genStep("Change the first rule's prioritiy from '%s' to '%s'." % (pri[0], pri[2]))
            self.spsessions2.execute("no qos-map map1 %s" % pri[0])
            self.spsessions2.execute("qos-map map1 %s match protocol ip any any" % pri[2])
            self.spsessions2.execute("qos-map map1 %s set traffic-class %s" % (pri[2], tc[0]))
            # Go to Webui, Monitoring -> Current Flows (detailed).
            # Find the QoS policy priority, verify it is priority 20.
            # Verify the traffic class is 1, LAN DSCP is af11, and WAN DSCP is af12.
            time.sleep(20)
            self.__verifyFlow(int(pri[1]), tc[0], dscp[0], dscp[1])
            # Delete all QoS policies.
            self.step.genStep('Delete all QoS policies.')
            deleteQoSPolicies(self.spsessions2)
            # Verify it takes the default policy.
            # Verify LAN QoS  is trust-lan, and WAN QoS is trust-lan.
            #self.__verifyFlow(str(pri[3]), tc[0], dscp[2], dscp[2])
            self.output = appliancePostBySp(tail_url=RestURL.QOS_MAPS, data=self.default_qos, sp=self.sps[1])
            time.sleep(10)
            #logger.info(self.output)

        # def tearDown(self):
        #     try:
        #         self.step.genStep('Restore all settings.')
        #         abortSendTrafficsByIperf(self.tgs2[0],self.tgs[0])
        #         clearAllTgInfos(self.tg_info)
        #     except Exception as e:
        #         self.step.genWarning("Exception: %s" % e)
        #     finally:
        #         self.spsessions2.execute("write memory")
        #         self.spsessions2.close()



