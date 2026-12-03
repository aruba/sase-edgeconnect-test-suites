import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.datapath_accesscontrollists,
    pytest.mark.TestAclDelete
]
class TestAclDelete(FlowsHelpers, TestCase):
    """
    vxoa-2937:Delete ACL
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in sps]
        self.tgs = createAllTgInfos()
        self.ports = self.drive_data['ports']
        if compareApplianceVersion(self.spsessions[0],'8.1.7'):
            self.val_ftp='Ftp'
        else:
            self.val_ftp='ftp'
        
    def test_AclDelete(self):
        self.acl_names = []
        self.step.genStep('Add ACL, add rule, set action as permit. Apply the changes.')
        for sess in self.spsessions:
            self.acl_names.append(genRandomChar('alphabet', 8))
            sess.execute("access-list %s 10 permit protocol ip any any" % self.acl_names[-1])
        
        self.step.genStep('Add a qos-map rule with the acl just created as the match criteria, with default set action. Apply the changes.')
        for i,sess in enumerate(self.spsessions):
            deleteQoSPolicies(sess)
            sess.execute("qos-map map1 10 match acl %s" % self.acl_names[i])
            sess.execute("qos-map map1 10 set traffic-class 1")
        
        self.step.genStep('Start the traffic from TG1 to TG2.')
        assert_true(self.verifyFlowsCount(expected=0, ports=self.drive_data['ports']))
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], self.ports)
        
        self.step.genStep('Go to Monitoring -> Flows(details). Find the qos policy priority, verify it is associated with the ACL rule.')
        for other_app in ['no']:
            assert_true(self.verifyFlowsCount(expected=1, other_app=other_app, ports=self.drive_data['ports']))
            details = self.getFlowDetailRest(col=3, val=self.val_ftp, other_app=other_app)
            act_prio = None
            for key in details['General']['QoS']:
                if 'Priority in Map' in key:
                    self.step.genInfo('%s Key contains "Priority in Map"' % key)
                    act_prio = details['General']['QoS'][key]
            self.step.genInfo('Exp priority: %s, act priority: %s.' % ('10', act_prio))
            assert_true(re.match(str('10'), act_prio) is not None)
        
        self.step.genStep('Stop the traffic.')
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        
        self.step.genStep('Navigate to Configuration -> Access Lists, change the set action as deny. Apply the changes.')
        for i, sess in enumerate(self.spsessions):
            sess.execute("access-list %s 10 deny protocol ip any any" % self.acl_names[i])
        
        self.step.genStep('Start the traffic from TG1 to TG2 again.')
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], self.ports)
        
        self.step.genStep('Go to Monitoring -> Flows(details). Find the qos policy priority, verify it is the default priority.')
        for other_app in ['no']:
            assert_true(self.verifyFlowsCount(expected=1, other_app=other_app, ports=self.drive_data['ports']))
            details = self.getFlowDetailRest(col=3, val=self.val_ftp, other_app=other_app)
            act_prio = None
            for key in details['General']['QoS']:
                if 'Priority in Map' in key:
                    self.step.genInfo('%s Key contains "Priority in Map"' % key)
                    act_prio = details['General']['QoS'][key]
            self.step.genInfo('Exp priority: %s, act priority: %s.' % ('default', act_prio))
            assert_true(re.match(str('default'), act_prio) is not None)
        
    def tearDown(self):
        try:
            self.step.genStep("Cleanup.")
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            clearAllTgInfos(self.tgs)
            for i,sess in enumerate(self.spsessions):
                deleteQoSPolicies(sess)
                sess.execute("no access-list %s" % self.acl_names[i])
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
