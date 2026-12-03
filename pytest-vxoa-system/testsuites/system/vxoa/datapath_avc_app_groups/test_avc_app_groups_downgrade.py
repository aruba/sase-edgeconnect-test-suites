import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import UpgradeAppliance
import appliancehelper

pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_app_groups,
    pytest.mark.test_avc_app_groups_downgrade,
    pytest.mark.skip()
]
class TestAVCAppGroupsDowngrade(SystemVxoaAvcAppGroupsTemp,TestCase):
    """
    VXOA-30944: AVC_App Groups_downgrade the appliance to same test version

    Steps:
    1. In test version create couple of user defined applications and application groups
    2. Add these to access list, route map and other policy maps.
    3. Upgrade the appliance to final_version and migrate the application groups
    4. Now downgrade the appliance to same test version version.
    5. Verify the old test version data is present

    author: jli
    """
    """
    Add/remove application groups via rest api after 8.1.6 version,
    modifier: lyang @2017-12-13
    """
    """
    Because we need to reboot empty-db after downgrade,so disabled it after <redacted-ip> version,
    modifier: lyang @2018-03-22
    """

    def init(self):
        self.orig_version = getApplianceVersion(self.spsessions[0], 'full')
        self.orig_version_2 = getApplianceVersion(self.spsessions[0], 'first_3d_str')
        logging.info('Appliance orig version is: ' + self.orig_version)
        self.test_version = self.drive_data['appliance_version'][1]
        self.final_version = self.drive_data['appliance_version'][0]
        self.tb = GmsTestGlobals.getTestbed().name

        self.application_name = 'test_new_user_app'
        self.app_group_name = "test_new_group"
        self.step.genStep("Show the original application groups of user definition on Orchestrator.")
        if self.beyond817 is False:
            pass
        else:
            resource_key = "?resourceKey=userdefined"
            self.userdefinitongroups = getGmsRestSession(GmsRestURL.APP_GROUPS_TAGS_USER_DEFINITION % resource_key)

        self.step.genInfo("Original user definiton groups: %s" % self.userdefinitongroups)
        self.upgrade814_flag = 0

    def before(self):
        self.upgradeToTestVersion()
        self.createUserDefinedApp()
        self.createAppGroups()
        self.verifyUserDefinitionAppGroups()

        self.configACLPolicy()
        self.configRoutePolicy()
        self.configQosPolicy()
        self.configOptPolicy()

        self.upgradeToHigherVersion()

        self.upgrade814_flag = 1
        self.upgradeToTestVersion()
        self.verifyUserDefinitionAppGroups()

        self.verifyACLPolicy()
        self.verifyOptPolicy()
        self.verifyQosPolicy()
        self.verifyRoutePolicy()

    def upgradeToTestVersion(self):
        #upgrade to test_version
        self.step.genInfo("upgrade to %s..." % self.test_version)
        self.specified_version = self.test_version

        if self.upgrade814_flag == 1 and self.orig_version_2 == self.test_version:
            self.specified_version = self.orig_version

        self.upgradeToSpecifiedVersion()

    def upgradeToSpecifiedVersion(self):
        self.step.genInfo("Initializing...")
        current_version = getApplianceVersion(self.spsessions[0], 'first_3d_str')
        self.current_version = current_version

        if self.current_version != self.specified_version:
            self.step.genStep("Install appliance with version %s using upgrade script." % self.specified_version)
            image = appliancehelper.getLatestImageVersion(self.specified_version)
            image_url = "http://mi3/builds/latest/image-%s.img" % image
            cmd_cd = "image upgrade %s" % image_url
            self.spsessions[0].execute(cmd_cd)
            self.spsessions[1].execute(cmd_cd)
            self.step.genInfo("Wait for 180 seconds.")
            time.sleep(180)
        else:
            self.step.genInfo("The current version is %s." % self.current_version)

        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.step.genStep("Verify appliance is installed correctly.")
        for i,sess in enumerate(self.spsessions):
            if len(self.specified_version.split('.')[:]) == 3:
                assert_equal(self.specified_version, getApplianceVersion(sess, 'first_3d_str'))
            elif len(self.specified_version.split('.')[:]) == 2:
                assert_equal(self.specified_version, getApplianceVersion(sess))
            else:
                assert_equal(self.specified_version, getApplianceVersion(sess, 'full'))

    def upgradeToHigherVersion(self):
        # upgrade to higher
        self.step.genStep("upgrade to %s or higher..." % self.final_version)
        self.specified_version = self.final_version
        self.upgradeToSpecifiedVersion()
        self.step.genInfo("Wait for 180 seconds to migrate the application groups.")
        time.sleep(180)

    def createUserDefinedApp(self):
        self.step.genStep('Create the new user defined application on appliance.')
        self.spsessions[0].execute('application 10 %s protocol ip src-ip any-ipv4 src-port any dst-ip any-ipv4 dst-port any dscp any vlan any' % self.application_name)
        time.sleep(15)

    def createAppGroups(self):
        self.step.genStep('Create the new Application Group on appliance.')
        response = self.spsessions[0].execute('application-group %s %s' % (self.app_group_name, self.application_name))
        result = re.findall(r'Cannot create Application Group %s.' % self.app_group_name, response)
        self.add_app_group_via_api = False
        if len(result) > 0:
            """
            Add/remove application groups via rest api,
            modifier: lyang @2017-12-13
            """
            self.add_app_group_via_api = True
            self.step.genInfo("Create application group via rest api")
            self.step.genInfo("Remove all user defined AppGroups if needed before adding")
            user_defined_app_tag = {}
            postGmsRestSession(GmsRestURL.APP_GROUPS_TAGS_USER_DEFINITION_POST, user_defined_app_tag)
            group_name = "%s" % self.app_group_name
            app_name = "%s" % self.application_name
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

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on appliance.')
        sess = self.spsessions[0]
        deleteRoutePolicies(sess)
        sess.execute('route-map map1 10 match matchstr application:%s' % self.app_group_name)
        sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[0])
        time.sleep(3)

    def verifyRoutePolicy(self):
        self.step.genInfo('Checking the old %s data of Route Policy is present.' % self.test_version)
        response = self.spsessions[0].execute("show route-map map1")
        match = re.findall(r'application:(.*)', response)

        assert_equal(match[0].split()[0], self.app_group_name)
        self.step.genStep('Verification that the old %s data of Route Policy is present.' % self.test_version)

    def configACLPolicy(self):
        self.step.genStep('Add ACL policy on appliance.')
        sess = self.spsessions[0]
        deleteOptPolicies(sess)
        sess.execute('access-list %s 10 permit matchstr application:%s' % (self.acl_name, self.app_group_name))
        time.sleep(3)

    def verifyACLPolicy(self):
        self.step.genInfo('Checking the old %s data of ACL Policy is present.' % self.test_version)
        response = self.spsessions[0].execute("show access-list %s" % self.acl_name)
        match = re.findall(r'application:(.*)', response)

        assert_equal(match[0].split()[0], self.app_group_name)
        self.step.genStep('Verification that the old %s data of ACL Policy is present.' % self.test_version)

    def configQosPolicy(self):
        sess = self.spsessions[0]
        deleteQoSPolicies(sess)
        self.step.genStep('Add QOS policy on appliance.')
        sess.execute('qos-map map1 10 match matchstr application:%s' % self.app_group_name)
        sess.execute('qos-map map1 10 set traffic-class 1 lan-qos trust-lan wan-qos trust-lan')
        time.sleep(3)

    def verifyQosPolicy(self):
        self.step.genInfo('Checking the old %s data of Qos Policy is present.' % self.test_version)
        response = self.spsessions[0].execute("show qos-map map1")
        match = re.findall(r'application:(.*)', response)

        assert_equal(match[0].split()[0], self.app_group_name)
        self.step.genStep('Verification that the old %s data of Qos Policy is present.' % self.test_version)

    def configOptPolicy(self):
        sess = self.spsessions[0]
        deleteOptPolicies(sess)
        self.step.genStep('Add opt policy on appliance.')
        sess.execute('opt-map map1 10 match matchstr application:%s' % self.app_group_name)
        sess.execute('opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp enable')
        time.sleep(3)

    def verifyOptPolicy(self):
        self.step.genInfo('Checking the old %s data of Opt Policy is present.' % self.test_version)
        response = self.spsessions[0].execute("show opt-map map1")
        match = re.findall(r'application:(.*)', response)

        assert_equal(match[0].split()[0], self.app_group_name)
        self.step.genStep('Verification that the old %s data of Opt Policy is present.' % self.test_version)

    def verifyAppGroupsDisplayed(self):
        pass

    def upgradeToOrigVersion(self):
        #restore to orig version
        current_version = getApplianceVersion(self.spsessions[0], 'full')
        self.current_version = current_version

        logging.info('Appliance current version is: ' + self.current_version)
        if self.current_version != self.orig_version:
            self.specified_version = self.orig_version
            self.step.genStep("Restore appliance with version %s using upgrade script." % self.specified_version)
            image = appliancehelper.getLatestImageVersion(self.specified_version)
            image_url = "http://mi3/builds/latest/image-%s.img" % image
            cmd_cd = "image upgrade %s" % image_url
            self.spsessions[0].execute(cmd_cd)
            self.spsessions[1].execute(cmd_cd)

            self.step.genInfo("Wait for 180 seconds.")
            time.sleep(180)

        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.step.genStep("Verify appliance is restored correctly.")
        for i, sess in enumerate(self.spsessions):
            assert_equal(self.specified_version, getApplianceVersion(sess, 'full'))

    def deleteAppGroups(self):
        self.step.genStep("Delete the app group on appliance...")
        self.spsessions[0].execute('no application-group %s' % self.app_group_name)

    def __restoreApplicationTags(self):
        self.step.genStep("Restore user defined AppGroups")
        postGmsRestSession(GmsRestURL.APP_GROUPS_TAGS_USER_DEFINITION_POST, self.userdefinitongroups)

    def deleteAppDefinition(self):
        self.step.genStep("Delete the user defined applications on appliance...")
        self.spsessions[0].execute('no application 10')

    def after(self):
        self.step.genStep('Delete route policy on appliance')
        deleteRoutePolicies(self.spsessions[0])

        self.step.genStep('Delete Opt policy on appliance')
        deleteOptPolicies(self.spsessions[0])

        self.step.genStep('Delete Qos policy on appliance')
        deleteQoSPolicies(self.spsessions[0])

        self.step.genStep('Delete ACL policy on appliance')
        self.deleteAllACLPolicies()

        if self.add_app_group_via_api:
            self.__restoreApplicationTags()
        else:
            self.deleteAppGroups()

        self.deleteAppDefinition()

        self.upgradeToOrigVersion()

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.after()

            self.__enableLocalSubnets('disable')
            resetTunnel()
            closeWanemCliSession(self.wanemsession)
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def test_AVCAppGroupsDowngrade(self):
        self.systemVxoaAvcAppGroupsTemp()
