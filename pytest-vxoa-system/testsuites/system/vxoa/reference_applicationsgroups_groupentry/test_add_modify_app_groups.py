import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.reference_applicationsgroups_groupentry,
    pytest.mark.TestAddModifyAppGroups
]
class TestAddModifyAppGroups(TestCase):
    """
    Testing adding application groups.
    author: ekundel
    Testlink: vxoa-2716, vxoa-2738
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.totalGroups = 5
        self.appsPerGroup = 2
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.sp_version = getApplianceVersion(self.spsession, "first_3d_int")
        self.step.genStep("Show the application groups of user definition on Orchestrator.")


        # compare current appliance version
        self.beyond818 = compareApplianceVersion(self.spsession, '8.1.8')
        self.beyond817 = compareApplianceVersion(self.spsession, '8.1.7')
        self.beyond816 = compareApplianceVersion(self.spsession, '8.1.6')
        if self.beyond818 is False:
            self.built_in_apps = sorted(applianceGet(RestURL.BUILTIN_APPS))
        else:
            self.built_in_apps = self.__getBuiltInApp(getGmsRestSession(GmsRestURL.APPLICATION_GROUP))

        if self.beyond817 is False:
            pass
        else:
            resource_key = "?resourceKey=userdefined"
            self.userdefinitongroups = getGmsRestSession(GmsRestURL.APP_GROUPS_TAGS_USER_DEFINITION % resource_key)
            self.step.genInfo("userdefinitongroups: %s" % self.userdefinitongroups)
    def __restoreApplicationTags(self):
        self.step.genStep("Restore user defined AppGroups")
        postGmsRestSession(GmsRestURL.APP_GROUPS_TAGS_USER_DEFINITION_POST, self.userdefinitongroups)

    def __getBuiltInApp(self, built_in_apps):

        built_in_apps_list = []
        for builtinapps in built_in_apps:
            for applicationName in builtinapps:
                built_in_apps_list.append(builtinapps[applicationName])
        return built_in_apps_list

    def __applyChangesAndVerify(self):
        self.step.genStep("Use Rest URL to verify the change is saved")
        rest_data = self.__parseAGRest()
        self.step.genInfo("Table data: %s, rest data: %s" % (self.app_groups, rest_data))
        assert_true(assertRecordsEqual(self.app_groups, rest_data))
    
    def __delAG(self):
        response = self.spsession.execute("show application-group")
        """
        CLI Ouputs are different:
        V8.1.6:
        SEL9-VX1000A (config) # show application-group
        Application-Groups
        ------------------
        citrix
        encrypted
        interactive
        real-time
        replication

        Before V8.1.6:
        SYSTEST3-VXA (config) # show application-group
        Application Group citrix : citrix-bcast,citrix-cgp,citrix-ica,citrix-ima
        Application Group encrypted : ddm_ssl,https,imap4s,ipsec,nntps,pop3s,smtps,ssh,telnets
        Application Group interactive : pcanywhere,pcoip,ssh,telnet,telnets,vnc,xwindows
        Application Group real-time : cisco_skinny,h_323,rtcp,rtp,rtp_mux,rtp_video,rtp_voice,rtsp,sip,sip_tls,t_120
        Application Group replication : app_assure_replication,app_assure_svr_backup,aspera,avamar,bluearc,celerra,centera,commvault,datadomain,doubletake,netvault_replication,recoverpoint,snapmirror,vplex,vsphere_replication_ini,vsphere_replication_ong,vvr,zerto_mgmt,zerto_replication
        """
        if self.beyond817  or self.sp_version == 0:
            self.__restoreApplicationTags()
        else:
            if self.beyond816:
                ags_tmp = re.split(r'\n+', response)
                ags=ags_tmp[3:] if len(ags_tmp)>3 else []
            else:
                ags = re.findall(r'Application Group (\S+) :', response)
            for ag in ags: self.spsession.execute("no application-group %s" % ag)
    
    def __parseAGRest(self):
        rest_data = applianceGet(RestURL.USER_APP_GROUPS)
        result = []
        list(map(lambda x: result.append([x, ','.join(sorted(rest_data[x].keys()))]), list(rest_data.keys())))
        return result
    
    def test_AddModifyAppGroups(self):
        self.__delAG()
        totalGroups = int(self.totalGroups)
        group = 1 
        self.app_groups = []

        if self.beyond817 is False:
            while group <= totalGroups:
                grp_name_new = 'groupTest{0}'.format(group)
                apps = ','.join(sorted(random.sample(self.built_in_apps, int(self.appsPerGroup))))
                self.app_groups.append([grp_name_new, apps])
                self.step.genStep("Adding Group %s: %s." % (group, grp_name_new))
                self.spsession.execute("application-group %s %s" % (self.app_groups[-1][0], self.app_groups[-1][1]))
                group += 1
            self.__applyChangesAndVerify()
            group = 1
            while group <= totalGroups:
                self.step.genStep("Delete the application group: %s." % self.app_groups[0][0])
                self.spsession.execute("no application-group %s" % self.app_groups[0][0])
                self.app_groups.pop(0)
                group += 1
            self.__applyChangesAndVerify()
        else:
            """Add/remove application groups via rest api,
            modifier: lyang @2017-11-28
            """
            while group <= totalGroups:
                grp_name_new = 'groupTest{0}'.format(group)
                apps = sorted(random.sample(self.built_in_apps, self.appsPerGroup))
                self.app_groups.append([grp_name_new, apps])
                group += 1

            self.step.genInfo("app_groups data: %s" % self.app_groups)
            self.appTagsBody = {}
            group_value = {}
            for group in self.app_groups:
                group_name = group[0]
                app_names = group[1]
                group_value["apps"] = app_names
                group_value["parentGroup"] = [""]
                self.appTagsBody["%s" % group_name] = group_value

            self.step.genStep("Adding Groups %s:" % self.appTagsBody)
            postGmsRestSession(GmsRestURL.APP_GROUPS_TAGS_USER_DEFINITION_POST, self.appTagsBody)
            self.__verifyFromAPI()

    def __verifyFromAPI(self):
        self.step.genStep("Use Rest URL to verify the change is saved")
        resource_key = "?resourceKey=userdefined"
        rest_data = getGmsRestSession(GmsRestURL.APP_GROUPS_TAGS_USER_DEFINITION % resource_key)
        result = []
        list(map(lambda x: result.append([x, ','.join(sorted(rest_data[x].keys()))]), list(rest_data.keys())))
        self.step.genInfo("Table data: %s, rest data: %s" % (self.appTagsBody, rest_data))
        assert_true(assertRecordsEqual(self.appTagsBody, rest_data))

    def tearDown(self):
        try:
            self.__delAG()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsession.execute("write memory")
            self.spsession.close()
