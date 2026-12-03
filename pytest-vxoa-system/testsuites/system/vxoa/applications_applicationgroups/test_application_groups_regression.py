import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.applications_applicationgroups,
    pytest.mark.test_application_groups_regression
]
class TestApplicationGroupsRegression(FlowsHelpers, TestCase):
    """
    Verify Application Groups using traffic flows.
    author: ekundel
    Testlink: vxoa-2902, vxoa-2904
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.group_name = self.drive_data['group_name'][0]
        self.app = self.drive_data['app_and_port'][0]
        self.port = self.drive_data['app_and_port'][1]
        self.step.genStep("Show the application groups of user definition on Orchestrator.")

        self.tgs = createAllTgInfos()

        self.sps = ApMgmGlobals.getallAppliance()
        self.allspsessions = []
        self.spsession = {}
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.allspsessions.append(app_sess)
            self.spsession[sp['name']] = app_sess
        self._enableSubnetSharing(sps=self.sps)

        self.sps= ApMgmGlobals.getAppliance()
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())

        # compare current appliance version
        self.beyond817 = compareApplianceVersion(self.spsession, '8.1.7')
        self.beyond815 = compareApplianceVersion(self.spsession, '8.1.5')
        self.beyond9520 = compareApplianceVersion(self.spsession, (lab_credentials.get('ip_0441')))
        if self.beyond817 is False:
            pass
        else:
            resource_key = "?resourceKey=userdefined"
            self.userdefinitongroups = getGmsRestSession(GmsRestURL.APP_GROUPS_TAGS_USER_DEFINITION % resource_key)
            self.step.genInfo("userdefinitongroups: %s" % self.userdefinitongroups)

    def __restoreApplicationTags(self):
        self.step.genStep("Restore user defined AppGroups")
        postGmsRestSession(GmsRestURL.APP_GROUPS_TAGS_USER_DEFINITION_POST, self.userdefinitongroups)


    def _enableSubnetSharing(self, sps=None, add_local_lan=True, add_local_wan=True, add_local_metric=0, rtmap_to_subshare="default_rtmap_to_subsh",
                            add_local_communities=False, local_communities="", local_asn_filter=False):
        self.step.genStep("Enabling Subnet sharing for all SPs")
        if sps is None:
            sps = self.sps
        self.beyond901 = compareApplianceVersion(self.spsession[self.sps[0]['name']], "9.0.1")
        if self.beyond901:
            subnet_data = {"auto_subnet": {"self": True, "vrf": { "0" : {"add_local_lan": True, "add_local_wan": True, "add_local_metric": add_local_metric,
                                                                         "rtmap_to_subshare": "default_rtmap_to_subsh", "add_local_communities": add_local_communities,
                                                                         "local_communities": local_communities, "local_asn_filter": local_asn_filter}}}}
        else:
            subnet_data = {"auto_subnet": {"self": True, "add_local_lan": True, "add_local_wan": True, "add_local_metric": add_local_metric,
                                           "rtmap_to_subshare": "default_rtmap_to_subsh", "add_local_communities": add_local_communities,
                                           "local_communities": local_communities, "local_asn_filter": local_asn_filter}}
        list(map(lambda x: appliancePostBySp(RestURL.SYSTEM, subnet_data, x), sps))
        self.step.genInfo("Subnet sharing enabled for all SPs")

    def test_ApplicationGroupsRegression(self):
        self.sp_version = getApplianceVersion(self.spsession, ret='first_4d_int')
        if self.beyond817 is False:
            self.step.genInfo("Appliance version is %s, it supports application-group adding in appliance" % self.sp_version)
            self.step.genStep("Remove all AppGroups if needed before adding")
            self.spsession.execute("no application-group %s" % self.group_name)
            self.step.genStep("Add an AppGroup")
            self.spsession.execute("application-group %s %s" % (self.group_name, self.app))
        else:
            """Add/remove application groups via rest api,
            modifier: lyang @2017-11-28
            """
            self.step.genStep("Remove all user defined AppGroups if needed before adding")
            user_defined_app_tag = {}
            postGmsRestSession(GmsRestURL.APP_GROUPS_TAGS_USER_DEFINITION_POST, user_defined_app_tag)
            group_name = "%s" % self.group_name
            app_name = "%s" % self.app
            user_defined_app_tag = {
                          group_name: {
                            "apps": [
                              app_name
                            ],
                            "parentGroup": [
                              ""
                            ]
                          }
                        }
            postGmsRestSession(GmsRestURL.APP_GROUPS_TAGS_USER_DEFINITION_POST, user_defined_app_tag)

        self.step.genStep("Add 2 new Route Policy rules")
        deleteRoutePolicies(self.spsession)
        self.tunnel = getTunnelInfo(self.spsession)['name']
        self.spsession.execute("route-map map1 10 match app %s" % self.group_name)
        self.spsession.execute("route-map map1 10 set tunnel %s" % self.tunnel)
        self.spsession.execute("route-map map1 20 match protocol tcp any any any 667")
        self.spsession.execute("route-map map1 20 set pass-through unshaped")
        self.step.genStep("Current Flows Page")
        assert_true(self.verifyFlowsCount(loops=120,expected=0,ports=[self.port, '667']))
        self.step.genStep("Start 2 traffic")
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], [self.port, '667'])
        self.step.genStep("Get data from flow table")
        assert_true(self.verifyFlowsCount(2, ports=[self.port, '667']))
        actual_flow = self.getFlows([3,17,26,27],ports=[self.port, '667'])
        if self.beyond817 or self.sp_version == 0:
            """
            Actual flows: [['cvs', '2401', 'tcp', 'gms_SYSTEST3-VXA_SYSTEST3-VXB'], ['tcp:667', '667', 'tcp', 'pass-through-unshaped']]
            """
            out_bound_tunnel = 'pass-through-unshaped'
            for num,flowDetails in enumerate(actual_flow):
                if out_bound_tunnel in flowDetails[3]:
                    flowDetails[3] = out_bound_tunnel
            expect_flow = [[self.app, self.port, 'tcp', self.tunnel],
                           ['tcp:667', '667', 'tcp', 'pass-through-unshaped']]
            if self.beyond9520:
                # Modifying as per kennedy's comment on VXOA-77055: Enforce Return Path is set as "Priority in Map" for outbound flow
                expect_flow = [[self.app, self.port, 'tcp', self.tunnel],
                               ['tcp:667', '667', 'tcp', self.tunnel]]
        elif self.beyond815:
            """
            Actual flows: [['cvs', '2401', 'tcp', 'gms_SYSTEST3-VXA_SYSTEST3-VXB'], ['unknown', '667', 'tcp', 'pass-through-unshaped']]
            or
            Actual flows: [['cvs', '2401', 'tcp', 'gms_SYSTEST3-VXA_SYSTEST3-VXB'], ['Unknown', '667', 'tcp', 'pass-through-unshaped']]
            """
            for num,flowDetails in enumerate(actual_flow):
                if flowDetails[0].lower() == 'unknown':
                    flowDetails[0] = flowDetails[0].lower()
            expect_flow = [[self.app, self.port, 'tcp', self.tunnel], ['unknown', '667', 'tcp', 'pass-through-unshaped']]
        else:
            expect_flow = [[self.app, self.port, 'tcp', self.tunnel], ['unassigned', '667', 'tcp', 'pass-through-unshaped']]
        self.step.genInfo("Actual flows: %s. Expected flows: %s" % (actual_flow, expect_flow))
        assert_true(assertRecordsEqual(actual_flow, expect_flow))
        
    def tearDown(self):
        try:
            self.step.genStep("Cleanup")
            abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
            clearAllTgInfos(self.tgs)
            deleteRoutePolicies(self.spsession)
            if self.beyond817 is False:
                self.spsession.execute("no application-group %s" % self.group_name)
            else:
                self.__restoreApplicationTags()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsession.execute("write memory")
            self.spsession.close()
