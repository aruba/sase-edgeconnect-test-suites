from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import base64

class SystemVxoaAvcAppGroupsTemp(FlowsHelpers, unittest.TestCase):
    """
    Steps of this template:
    1. Get all application groups on orchetsrator.
    2. Get all application groups on appliance.
    3. Verify that all the application groups are displayed in "show application-group" command
    4. Send the traffic through the app group and verify that the app group is displayed in tunbug 722; tunbug 723

    author: jli
    """
    #Overload the 'init' method to initialize or change variable
    def init(self):
        self.port = None
        self.protocol = None
        self.protocol_desc = None
        self.final_version = None
        self.specified_version = None
        self.orig_version = None
        self.current_version = None


        #Overload the 'after' method for some special cases
    def after(self):
        pass

    def before(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['tga', 'tgb'])
        self.tga = self.tgs_info[0] # Traffic Generator A
        self.tgb = self.tgs_info[1] # Traffic Generator B
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsession = createWanemCliSession()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.acl_name = genRandomChar("alphabet", 8)

        self.app_group_name = None
        self.application_name = None
        self.policy = None
        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")
        self.tga['tgsess'].execute('ifdown eth0;ifup eth0')
        self.init()

    def systemVxoaAvcAppGroupsTemp(self):
        self.__enableLocalSubnets()
        self.tunnelName = self.createTunnels()
        time.sleep(5)
        self.__verifyTunnelStatus()

        self.verifyAppGroupsDisplayed()
        self.before()

    def getAppGroupsListOnOrch(self):
        self.step.genStep("Show all application groups on Orchestrator.")
        applicationTags = getGmsRestSession(GmsRestURL.APP_GROUPS_TAGS_ALL)
        # self.step.genInfo("applicationTags: %s" % applicationTags)

        app_group_list_orch = []
        for i in range(len(applicationTags)):
            application_group = applicationTags[list(applicationTags.keys())[i]]['group']
            app_group_list_orch.append(application_group)

        # self.step.genInfo("application_group_list: %s" % app_group_list_orch)
        return app_group_list_orch

    def getAppGroupsListOnAppliance(self):
        self.step.genStep("Show all application groups on appliance.")
        applicationTags = applianceGet(RestURL.APPLICATION_TAGS)
        app_group_appliance = list(applicationTags.keys())

        self.step.genInfo("application_group_appliance: %s" % app_group_appliance)
        return app_group_appliance

    def createAppGroups(self):
        self.step.genStep("Add the new application group on orchetsrator.")
        appTagsBody = {
            self.app_group_name: {
            "apps": [self.application_name],
            "parentGroup": [""]
            }
        }
        postGmsRestSession(GmsRestURL.APP_GROUPS_TAGS_USER_DEFINITION_POST, appTagsBody)

    def verifyUserDefinitionAppGroups(self, loops=30):
        self.step.genStep("Show the new application groups on appliance.")
        flag = 0
        for i in range(loops):
            response = self.spsessions[0].execute("show application-group %s" % self.app_group_name)
            group_data = re.findall(r'Application Group (.*)', response)[0].split(':')

            if group_data[0].strip().lower() == self.app_group_name and group_data[1].strip().lower() == self.application_name:
                self.step.genStep("Verification that the new app group is using show application-group command")
                flag = 1
                break
            else:
                self.step.genInfo("Waiting 30s to get the synchronous data...")
                time.sleep(30)
        if flag == 0:
            assert_true(False, "The app group is not in appliance.")

    def verifyAppGroupsDisplayed(self):
        list1 = self.getAppGroupsListOnOrch()
        list2 = self.getAppGroupsListOnAppliance()

        s = set(list1)
        t = set(list2)
        v = list(t.difference(s))
        self.step.genInfo("Difference group names: %s, it should be None" % v)

        s1 = s.issubset(t)

        assert_equal(True, s1)
        self.step.genInfo("Verification that all the application groups are displayed in 'show application-group' command")

    def createPortProtocol(self):
        self.step.genStep("Add the new application definition with TCP Port.")

        port_protocol_data = {
            "port": self.port,
            "protocol": self.protocol,
            "name": self.application_name,
            "description": self.protocol_desc,
            "priority": 50,
            "disabled": False
        }
        postGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG % (self.port, self.protocol), port_protocol_data)

    def verifyPortProtocolOnGMS(self):
        self.step.genStep("The new application definition with type IP TCP Port is added successfully on GMS.")
        resourceKey = "?resourceKey=userDefined"
        portProtocolConfig = getGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_GET%resourceKey)
        self.step.genInfo("portProtocolConfig: %s" % portProtocolConfig)

        assert_equal(portProtocolConfig[str(self.port)][0]['port'], str(self.port))
        time.sleep(5)

    def verifyPortProtocolOnAppliance(self, loops=100):
        self.step.genStep("The new application definition is reflected on the appliance.")
        if self.beyond817:
            self.step.genInfo("Check whether this new app definition is in /var/opt/tms/portProtocolClassification/portProtocolClassificationPortRange")
        else:
            self.step.genInfo("Check whether this new app definition is in /var/opt/tms/portProtocolClassification/portProtocolClassification")
        applianceCliToShell(self.spsessions[0])

        foundflag = 0
        for i in range(loops):
            if self.beyond817:
                cmd_cd = "grep '%s' /var/opt/tms/portProtocolClassification/portProtocolClassificationPortRange" % self.protocol_desc
            else:
                cmd_cd = "grep '%s' /var/opt/tms/portProtocolClassification/portProtocolClassification" % self.protocol_desc
            response = self.spsessions[0].execute(cmd_cd)
            lines = response.split("\r\n")
            lines_count = len(lines)

            for j in range(lines_count):
                # 1015|17|test|50||test UDP Port
                row = lines[j].strip().split("|")
                if row[0] == str(self.port) and row[1] == str(self.protocol) and row[2] == self.application_name and row[5] == self.protocol_desc:
                    self.step.genStep("The new app definition is %s TCP Port." % self.port)
                    foundflag = 1
                    break
                else:
                    time.sleep(5)

            if foundflag == 1:
                break

        if foundflag == 0:
            assert_true(False, "Don't find the new app definition.")

        applianceShellToCli(self.spsessions[0])

    def deleteAppDefinition(self):
        self.step.genStep("Delete the new application definition on GMS.")
        deleteGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG % (self.port, self.protocol))

    def deleteAppGroups(self):
        self.step.genStep("Add the other app group to replace the previous group on orchetsrator...")
        application_name_other = "tcp_port_old"
        app_group_name_other = "test_old_app_group"

        appTagsBody = {
            app_group_name_other: {
            "apps": [application_name_other],
            "parentGroup": [""]
            }
        }
        postGmsRestSession(GmsRestURL.APP_GROUPS_TAGS_USER_DEFINITION_POST, appTagsBody)

        self.step.genStep("Show the new application groups on appliance.")
        flag = 0
        for i in range(20):
            response = self.spsessions[0].execute("show application-group %s" % self.app_group_name)
            group_data = re.findall(r'Application Group (.*)', response)[0].split(':')

            if group_data[0].strip() == self.app_group_name and group_data[1].strip() == self.application_name:
                self.step.genInfo("Waiting 30s to get the synchronous data...")
                time.sleep(30)
            else:
                self.step.genInfo("The app group %s is not in appliance." % self.app_group_name)
                flag = 1
                break

        if flag == 0:
            assert_true(False, "The app group is still in appliance.")

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def createTunnels(self):
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep('Use CLI to create a new tunnel between appliances.')
        tunnel_names = []
        for i,sess in enumerate(self.spsessions):
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            local_ip = self.tga['app_ip'].strip() if i == 0 else self.tgb['app_ip'].strip()
            remote_ip = self.tgb['app_ip'].strip() if i == 0 else self.tga['app_ip'].strip()
            #name = "%s_%s_to_%s" % (hostname, local_ip, remote_ip)
            # (.) not allowed in tunnel name when create tunnel
            name = "%s" % hostname
            tunnel_names.append(name)
            sess.execute("interface tunnel %s create %s %s 32 auto udp" % (name, local_ip, remote_ip))
            sess.execute("interface tunnel %s admin up" % name)
        return tunnel_names

    def __verifyTunnelStatus(self):
        self.step.genStep('Verify that tunnel state changes to up')
        for sess in self.spsessions:
            for i in range(30):
                response = getTunnelInfo(sess)
                if response['Oper'] == 'Up - Active' or response['Oper'] == 'Up - Active - Idle':
                    return True
                self.step.genInfo('Wait for 10 seconds.')
                time.sleep(10)
            return False

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr app_group:%s' % self.app_group_name)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def configACLPolicy(self):
        self.step.genStep('Add ACL policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteOptPolicies(sess)
            self.step.genStep('Add acl policy on appliance %s ' % app)
            sess.execute('access-list %s 10 permit matchstr app_group:%s' % (self.acl_name, self.app_group_name))
        time.sleep(3)

    def configQosPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteQoSPolicies(sess)
            self.step.genStep('Add QOS policy on appliance %s ' % app)
            sess.execute('qos-map map1 10 match matchstr app_group:%s' % self.app_group_name)
            sess.execute('qos-map map1 10 set traffic-class 1 lan-qos trust-lan wan-qos trust-lan')
        time.sleep(3)

    def configOptPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteOptPolicies(sess)
            self.step.genStep('Add opt policy on appliance %s ' % app)
            sess.execute('opt-map map1 10 match matchstr app_group:%s' % self.app_group_name)
            sess.execute('opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp enable')
        time.sleep(3)

    def getTunbug(self):
        msg1 = 'tunbug 722'
        self.spsessions[0].execute(msg1)
        time.sleep(2)

        msg = 'tunbug 723'
        response = self.spsessions[0].execute(msg).split('\r\n')
        time.sleep(3)
        #App Tags:
        #App Tags:  test_app_group
        flag = 0
        for line in response:
            if "App Tags:" in line:
                app_group = line.split(':')
                if app_group[1].strip() == self.app_group_name:
                    self.step.genInfo('Verify that the app group %s is displayed in tunbug 723' % self.app_group_name)
                    flag = 1
                    break
        if flag == 0:
            assert_true(False, "Don't find the matching app group.")

    def deleteAllACLPolicies(self):
        for i,spsession in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep('Delete ACL policy on appliance %s' % app)
            response = spsession.execute("show access-list")
            acl = re.findall(r'ACL (.*) configuration', response)
            list(map(lambda x: spsession.execute("no access-list %s" % x), acl))

    def sentTraffic(self):
        abortSendTrafficsByIperf(self.tgb, self.tga)
        time.sleep(3)

        self.step.genStep('Send traffic...')
        self.__clearFlows()
        sendTrafficsOnPortsByIperf(self.tgb, self.tga, [str(self.port)])

    def __clearFlows(self):
        for i,sess in enumerate(self.spsessions):
            sess.execute('active-flows reset-all')
        time.sleep(3)

    def verifyFlowDetails(self, loops=10, other_app='no', ports=[], priority='10'):
        self.step.genStep('Verify flow is displayed.')
        flag = 0

        for i in range(loops):
            flows = self.getFlows([3, 17, 26, 27], other_app, ports=ports)
            self.step.genInfo("---------Loop %s: %s." % (i + 1, flows))
            for j in range(len(flows)):
                if flows[j][0].lower() == self.application_name.lower() and flows[j][1] == str(self.port):
                    self.step.genStep('Application: %s and Port: %s, show in the current flow' % (self.application_name, str(self.port)))

                    flowDetails = self.getFlowDetailRest(val=str(self.port))
                    if self.policy == 'Optimization' and "Optimization" in list(flowDetails.keys()):
                        details = flowDetails['Optimization']
                        policy = 'Optimization'
                    else:
                        details = flowDetails['General']
                        policy = 'Route'
                    route_priority = None
                    for key in details[policy]:
                        if 'Priority in Map' in key:
                            self.step.genInfo('%s Key contains "Priority in Map"' % key)
                            route_priority = details[policy][key]
                    self.step.genInfo(
                        'In the current flow detail, About route, Expected map: map1, priority: %s.' % route_priority)
                    if route_priority is None:
                        self.step.genInfo('"Priority in Map" not found in %s' % details[policy])
                    if flowDetails['General']['Route']['Map Name'] == 'map1' and re.match(str(priority), route_priority) is not None and flowDetails['General']['Route']['Application Group'] == self.app_group_name:
                        self.step.genInfo('In the current flow detail, About route, Expected map: map1, priority: %s, Application Group: %s' % (priority, self.app_group_name))
                        self.step.genInfo('Verification that the traffic go through the setting Route Policies.')

                    if self.policy:
                        assert_equal(details[self.policy]['Map Name'], 'map1')
                        assert_true(re.match(str(priority), route_priority) is not None)
                        self.step.genInfo('In the current flow detail, About %s, Expected map: map1, priority: %s.' % (self.policy, priority))
                        self.step.genInfo('Verification that the traffic go through the setting %s Policies.' % self.policy)

                    flag = 1
                    break
            if flag == 1:
                break
            else:
                time.sleep(1)

        if flag == 0:
            assert_true(False, "Don't find the matched app group in the current flow.")

    def addLanRoutes(self):
        self.step.genStep('Add LAN route on appliance A')
        if self.beyond817:
            self.spsessions[0].execute('subnet 0.0.0.0/0 nexthop %s dir from-wan' % self.tga['datapath_ip'].strip())
        else:
            self.spsessions[0].execute('ip datapath route 0.0.0.0 /0 %s metric 10' % (self.tga['datapath_ip'].strip()))
        time.sleep(3)

    def deleteLanRoutes(self):
        self.step.genStep('Delete LAN route on appliance A')
        self.spsessions[0].execute('no ip datapath route 0.0.0.0 /0 %s' % (self.tga['datapath_ip'].strip()))

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.after()

            #self.__enableLocalSubnets('disable')
            resetTunnel()
            closeWanemCliSession(self.wanemsession)
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
