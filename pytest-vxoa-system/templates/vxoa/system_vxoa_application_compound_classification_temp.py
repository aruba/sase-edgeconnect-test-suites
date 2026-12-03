import lab_credentials
from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import UpgradeAppliance
import os
import appliancehelper

class SystemVxoaAppCompoundClassificationTemp(FlowsHelpers,TestCase):
    """
    Steps of this template:
    1. Create the new Application Definitions with type Compound on GMS
    2. Verify that the new Application Definition is added successfully on GMS
    3. Verify that the new Application Definition will pushed to appliances
    4. Config policy: ACL,NAT,OPT,QOS,ROUTE
    5. Send traffic for the new app definition
    6. Verify that the flow is displaying the application
    7. Change the name for exiting Application Definitions and make sure it is updated everywhere.
       Verify this by sending traffic
    8. Disable the app definition
    9. Send the traffic for the disabled app and see if it gets classified.
    10. Delete the user defined IP protocol application and make sure that the list is updated

    author: Roxanne
    """
    #Overload the 'init' method to initialize or change variable
    def init(self):
        self.protocol = ""
        self.either_port = ""
        self.src_port = ""
        self.dst_port = ""

        # ip/subnet <redacted-ip>/32 or <redacted-ip>-220
        self.either_ip = ""
        self.src_ip = ""
        self.dst_ip = ""

        # domain: use * in the beginning or end to match everything
        self.either_dns = ""
        self.src_dns = ""
        self.dst_dns = ""

        # service
        self.either_address_map = ""
        self.src_address_map = ""
        self.dst_address_map = ""

        self.either_geo = ""
        self.src_geo = ""
        self.dst_geo = ""

        self.interface = ""
        self.dscp = ""

        self.notes = ""

        #0-100 default built-in application: 50, 75
        self.confidence = 100

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['tga', 'tgc'])
        self.tga = self.tgs_info[0] # Traffic Generator A
        self.tgc = self.tgs_info[1] # Traffic Generator D
        self.sps_name = ['ecva', 'ecvd']
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsession = createWanemCliSession()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tb = GmsTestGlobals.getTestbed().name
        self.gms_host = GmsTestGlobals.getGMSHost()
        self.gmssession = session.Gms_Shell(self.gms_host)
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

        self.aclname = "acltest"
        self.app_id = 1000
        self.compound_name = genRandomChar("alphabet", 8)
        self.compound_file = "/var/opt/tms/compoundClassification/compoundClassification"
        self.policy = None
        self.appName = self.compound_name + " (compound)"
        self.priority = ['10', '20']
        self.beyond819 = compareApplianceVersion(self.spsessions[0], "8.1.9")
        self.isAclConfigured = False
        self.init()

    def systemVxoaAppCompoundClassificationTemp(self):
        self.before()
        self.createAppDefinition()
        self.verifyAppDefinitionOnGMS()
        self.verifyAppDefinitionOnAppliance()
        self.configPolicy()
        self.sendTraffic()
        self.changeAppDefinition()
        self.sendTraffic()
        self.disableAppDefinition()

    def systemVxoaAppCompoundClassificationNoChangeAppTemp(self):
        self.before()
        self.createAppDefinition()
        self.verifyAppDefinitionOnGMS()
        self.verifyAppDefinitionOnAppliance()
        self.configPolicy()
        self.sendTraffic()
        self.disableAppDefinition()

    def systemVxoaAppCompoundClassificationUpgradeTemp(self):
        """
        1. Check current appliance version if 817, gms version if 8.2
        2. if not 817, then upgrade appliance to 817, gms upgrade to 8.2
        3. Create uda template and apply on spa and spd
        4. Appliance upgrade to 818, gms upgrade to 8.4
        5. Check compound rules
        6. Restore to current version
        """
        if self.orig_version not in (self.test_version, self.final_version):
            self.step.genInfo('This test case only test %s to  %s' % (self.test_version, self.final_version))
            sys.exit(0)
        self.checkCurrentGMSVersion()
        self.checkCurrentApplianceVersion()
        self.createUDATemplate()
        self.installGMS()
        self.installImage()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.verifyAppDefinitionMigratedOnGMS()

    def createAppDefinition(self):
        self.step.genStep("Add the new application definition with type Compound.")
        compoundConfig = {
            "id": self.app_id,
            "name": self.compound_name,
            "confidence": self.confidence,
            "description": self.notes,
            "protocol": self.protocol,
            "dst_port": self.dst_port,
            "src_port": self.src_port,
            "either_port": self.either_port,
            "src_ip": self.src_ip,
            "dst_ip": self.dst_ip,
            "either_ip": self.either_ip,
            "src_dns": self.src_dns,
            "dst_dns": self.dst_dns,
            "either_dns": self.either_dns,
            "src_service": self.src_address_map,
            "dst_service": self.dst_address_map,
            "either_service": self.either_address_map,
            "src_geo": self.src_geo,
            "dst_geo": self.dst_geo,
            "either_geo": self.either_geo,
            "vlan": self.interface,
            "dscp": self.dscp,
            "disabled": False
        }
        self.step.genInfo("Compound configuration : %s" % compoundConfig)
        postGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_POST % self.app_id, compoundConfig)
        time.sleep(150)

    def changeAppDefinition(self):
        pass

    def disableAppDefinition(self, b_disabled=True):
        self.step.genStep("Disable the new application definition")
        compoundConfig = {
            "id": self.app_id,
            "name": self.compound_name,
            "confidence": self.confidence,
            "description": self.notes,
            "protocol": self.protocol,
            "dst_port": self.dst_port,
            "src_port": self.src_port,
            "either_port": self.either_port,
            "src_ip": self.src_ip,
            "dst_ip": self.dst_ip,
            "either_ip": self.either_ip,
            "src_dns": self.src_dns,
            "dst_dns": self.dst_dns,
            "either_dns": self.either_dns,
            "src_service": self.src_address_map,
            "dst_service": self.dst_address_map,
            "either_service": self.either_address_map,
            "src_geo": self.src_geo,
            "dst_geo": self.dst_geo,
            "either_geo": self.either_geo,
            "vlan": self.interface,
            "dscp": self.dscp,
            "disabled": b_disabled
        }
        postGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_POST % self.app_id, compoundConfig)
        self.verifyAppDefinitionOnGMS()
        time.sleep(5)
        self.verifyAppDefinitionOnAppliance(exist=False)

    def deleteAppDefinition(self):
        self.step.genStep("Delete the new application definition on GMS.")
        deleteGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_DELETE % self.app_id)

    def verifyAppDefinitionOnGMS(self, exist=True):
        self.step.genStep(
            "The new/updated application definition with type Compound is added/updated successfully on GMS.")
        compoundData = getGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_GET)
        self.step.genInfo("compoundData: %s" % compoundData)
        if exist:
            assert_true(self.compound_name == compoundData[str(self.app_id)]['name'])
        else:
            assert_true(compoundData == {})

    def verifyAppDefinitionOnAppliance(self, loop=20, exist=True):
        self.step.genStep("Verify the new/updated application definition with Compound type is applied to the appliance.")
        applianceCliToShell(self.spsessions[0])

        # 10 | WiFiCalling | 100 | protocol:udp, either_port:4500, either_dns:*wo.vzwwo.com
        # 20 | test | 5 | protocol:63, either_port:20 - 30, either_ip:<redacted-ip> - 220, either_dns:*google.it, either_geo:Australia
        cmd = "cat %s" % self.compound_file
        flag = False
        for i in range(loop):
            response = self.spsessions[0].execute(cmd)
            lines = response.splitlines()
            self.step.genInfo(lines)
            lines_count = len(lines)
            rows = []
            for j in range(lines_count):
                row = lines[j].split("|")
                rows.append(row[1:3])
            self.step.genInfo(rows)
            self.step.genInfo([self.compound_name, self.confidence])
            flag = ([self.compound_name, str(self.confidence)] in rows) == exist
            if flag:
                if exist:
                    self.step.genInfo(
                        "The new/updated app definition %s is in compound file: %s " % (self.compound_name, self.compound_file))
                else:
                    self.step.genInfo(
                        "The new/updated app definition %s is not in compound file: %s " % (self.compound_name, self.compound_file))
                break
            else:
                time.sleep(loop)

        applianceShellToCli(self.spsessions[0])
        assert_true(flag)

    def verifyAppDefinitionOnTunbug(self):
        self.step.genStep("Verify the new application definition with Compound type is in tunbug gh.")
        cmd = 'tunbug gh'

        # ACMAP acmap1: <ACTIVE> entries:2
        #Priority:10, Rule:src_ip:<redacted-ip>/32,dst_ip:<redacted-ip>/32,protocol:Icmp, Name:comicmp, Confidence:100
        #Priority:20, Rule:src_port:4500,dst_port:4500,protocol:udp,either_dns:*wo.vzwwo.com, Name:WiFiCalling, Confidence:100
        flag = False
        response = self.spsessions[0].execute(cmd).split('\r\n')
        for line in response:
            if self.compound_name in line:
                self.step.genInfo(
                    'Verify that the compound name: %s is displayed in tunbug gh' % self.compound_name)
                flag = True
                break
        assert_true(flag)

    def configPolicy(self):
        pass

    def configRoutePolicy(self):
        deleteRoutePolicies(self.spsessions[0])
        self.step.genStep('Add route policy on spa.')
        self.spsessions[0].execute('route-map map1 10 match matchstr application:%s' % self.compound_name)
        self.spsessions[0].execute('route-map map1 10 set auto-optimize if-down pass-through')
        time.sleep(200)

    def configACLPolicy(self):
        self.deleteACLPolicies()
        self.step.genStep('Add ACL policy on spa.')
        self.spsessions[0].execute('access-list %s 10 permit matchstr application:%s' % (self.aclname, self.compound_name))
        time.sleep(3)

    def configQosPolicy(self):
        deleteQoSPolicies(self.spsessions[0])
        self.step.genStep('Add Qos policy on spa.')
        self.spsessions[0].execute('qos-map map1 10 match matchstr application:%s' % self.compound_name)
        self.spsessions[0].execute('qos-map map1 10 set traffic-class 1 lan-qos trust-lan wan-qos %s' % self.dscp)
        time.sleep(3)

    def configOptPolicy(self):
        deleteOptPolicies(self.spsessions[0])
        self.step.genStep('Add Opt policy on spa.')
        self.spsessions[0].execute('opt-map map1 10 match matchstr application:%s' % self.compound_name)
        self.spsessions[0].execute('opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp enable')
        time.sleep(3)

    def configNatPolicy(self):
        self.deleteNatPolicies()
        self.step.genStep('Add Nat policy on ecvd.')
        self.spsessions[1].execute('system nat-all-inbound nat-ip auto fallback disable')
        self.spsessions[1].execute('nat-map map1 10 match matchstr application:%s' % self.compound_name)
        self.spsessions[1].execute(
            'nat-map map1 10 set nat-type source-nat direction inbound nat-ip %s fallback disable' % (lab_credentials.get('ip_0658')))
        time.sleep(3)

    def createTunnels(self):
        spa_wan0 = self.tb_para['SP1_APPIP']
        spd_wan0 = self.tb_para['SP4_APPIP']
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep('Use CLI to create a new tunnel between appliances.')
        tunnel_names = ['a2d', 'd2a']
        for i, sess in enumerate(self.spsessions):
            local_ip = spa_wan0 if i == 0 else spd_wan0
            remote_ip = spd_wan0 if i == 0 else spa_wan0
            sess.execute("interface tunnel %s create %s %s 32 auto gre" % (tunnel_names[i], local_ip, remote_ip))
            sess.execute("interface tunnel %s ipsec preshared-key 12345678" % tunnel_names[i])
            sess.execute("interface tunnel %s ipsec enable" % tunnel_names[i])
            sess.execute("interface tunnel %s admin up" % tunnel_names[i])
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

    def sendTraffic(self):
        self.sendTrafficByPing()

    def sendTrafficByPing(self):
        self.pinging(self.drive_data['domain'][1])
        if self.beyond819 and self.isAclConfigured:
            self.verifyPingFlow(self.appName, exp_priority='10 (ACL: 10)')
        else:
            self.verifyPingFlow(self.appName)
        pingAbort(self.tga)
        time.sleep(3)

    def pinging(self, ipdst):
        self.step.genStep("Send ping traffic.")
        self.__clearFlows()
        self.tga['tgsess'].execute('wget <redacted-domain>')
        time.sleep(5)
        self.tga['tgsess'].execute('nohup ping %s &' % ipdst)
        time.sleep(3)

    def __clearFlows(self):
        self.spsessions[0].execute('active-flows reset-all')
        time.sleep(3)

    def verifyPingFlow(self, exp_application, exp_priority='10'):
        """
        Verify flow application is correctly by checking flow details.
        "Priority in Map", "Application"
        :param exp_application:
        :param exp_priority:
        :return:
        """
        if self.policy != 'NAT':
            details = self.getFlowDetailRest(self.tga['datapath_ip'], self.drive_data['ip'][2], '0', self.compound_name,
                                             self.sps[0])
            act_application = details['General']['Route']['Application']
            self.step.genInfo("Verify flow details-Application: Actual: %s, Expected: %s." % (
                act_application, exp_application))
            assert_equal(act_application, exp_application)

            if self.policy == 'Optimization':
                if self.policy in list(details['General'].keys()):
                    details = details['General'][self.policy]
                if self.policy in list(details.keys()):
                    details = details[self.policy][self.policy]
            else:
                details = details['General'][self.policy]

            if 'Priority in Map (ACL)' in details:
                act_priority = details['Priority in Map (ACL)']
            else:
                act_priority = details['Priority in Map']

            self.step.genInfo("Verify flow details-Priority in Map: Actual: %s, Expected: %s." % (
                act_priority, exp_priority))
            assert_true(exp_priority in act_priority)

        else:
            details = self.getFlowDetailRest(self.tga['datapath_ip'], self.tgc['datapath_ip'], '0', self.compound_name,
                                             self.sps[1])
            act_application = details['General']['Route']['Application']
            self.step.genInfo("Verify flow details-Application: Actual: %s, Expected: %s." % (
                act_application, exp_application))
            assert_equal(act_application, exp_application)

            #if self.beyond819:
             #   act_type = details['NAT']['NAT']['NAT type']
            if not self.beyond819:
                act_type = details['NAT Info']['NAT']['NAT type']
                self.step.genInfo("Verify flow details-Nat type: Actual: %s, Expected: source-nat." % act_type)
                assert_equal(act_type, 'source-nat')

    def getFlowDetailRest(self, src_ip, dst_ip, port, app, sp):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        :param src_ip:
        :param dst_ip:
        :param port:
        :param sp:
        :return:
        """
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s, app: %s)." % (src_ip, dst_ip, port, app))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        self.step.genInfo(flows)
        flow = \
        [x for x in flows if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])
                         and app == x[3]][0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def deleteACLPolicies(self):
        self.spsessions[0].execute("no access-list %s 10" % self.aclname)

    def deleteNatPolicies(self):
        self.spsessions[1].execute("no nat-map map1 10")

    def checkCurrentApplianceVersion(self):
        self.step.genStep("Check current appliance version")
        if self.orig_version != self.test_version:
            self.step.genStep("Install appliance A and D with version %s using upgrade script." % self.test_version)
            #latest_release_version = appliancehelper.getLatestImageVersion(self.test_version)
            latest_release_version = self.getReleaseImageVersion(self.test_version)
            self.installAppliance(latest_release_version, self.spsessions[0])
            self.installAppliance(latest_release_version, self.spsessions[1])

            self.__reboot_appliance()

            list(map(lambda x: x.close(), self.spsessions))
            self.spsessions = [ApplianceSession(x) for x in self.sps]
            self.step.genStep("Verify appliance is installed correctly.")
            for i, sess in enumerate(self.spsessions):
                if len(self.test_version.split('.')[:]) == 3:
                    assert_equal(self.test_version, getApplianceVersion(sess, 'first_3d_str'))
                else:
                    assert_equal(self.test_version, getApplianceVersion(sess))

    def __getVersionRegExString(self):
        return "\d+\.\d+\.\d+\.\d+_\d+[p]?"

    def getReleaseImageVersion(self, branch):
        url = "http://hq-img-srv/builds/releases/"
        resp = urllib.request.urlretrieve(url)
        with open(resp[0]) as f:
            content = f.readlines()

        patt = re.compile(self.__getVersionRegExString())
        matches = patt.findall(str(content))
        unique_matches = list(set(matches))
        unique_matches.sort()
        prefix = branch
        if (branch == "trunk"):
            prefix = ("0.0.0.0")

        patt = re.compile(prefix.replace(".", "\\."))
        matchedBuild = None
        for build in unique_matches:
            # find the last entry which matches the prefix
            # that is the latest build for that branch
            if (patt.match(build) is not None):
                # match - remember it
                matchedBuild = build

        if matchedBuild is not None:
            return re.findall(self.__getVersionRegExString(), matchedBuild)[0]
        else:
            raise Exception("Unable to find a matching build...")

    def installAppliance(self, version, sp):
        #self.image_url = "http://hq-img-srv/builds/latest/%s/image-%s.img"
        self.image_url = "http://hq-img-srv/builds/releases/%s/image-%s.zip"
        image_url = self.image_url % (version, version)
        UpgradeAppliance.upgrade_func(sp, version, image_url)

    def __reboot_appliance(self):
        for i in range(2):
            self.spsessions[i].execute('wr m')
            self.spsessions[i].execute('reboot')
            session.waitForAppliancesToReboot([self.spsessions[i]])
            time.sleep(50)

    def checkCurrentGMSVersion(self):
        self.step.genStep("Check current Orchestrator version")
        if self.test_version_gms not in self.orig_version_gms:
            self.upgradeToSpecifiedGMSVersion(self.test_version_gms)

    def upgradeToSpecifiedVersion(self, specified_version):
        self.step.genStep("Install appliance with version %s using upgrade script." % specified_version)
        UpgradeAppliance.main(['', '-t', self.tb, '-b', specified_version])
        self.step.genInfo("Wait for 180 seconds.")
        time.sleep(180)
        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.step.genStep("Verify appliance is installed correctly.")
        for i, sess in enumerate(self.spsessions):
            if len(specified_version.split('.')[:]) == 3:
                assert_equal(specified_version, getApplianceVersion(sess, 'first_3d_str'))
            else:
                assert_equal(specified_version, getApplianceVersion(sess))

    def upgradeToSpecifiedGMSVersion(self, specified_version):
        self.step.genStep("Install Orchestrator with version %s using cmd." % specified_version)
        gms = GmsTestGlobals.getGMSHost()
        cmd = "sshpass -p <set-gms-root-password> ssh root@%s /root/dailyupdate.sh -v %s >/dev/null" % (gms['mgmt_addr'], specified_version)
        os.system(cmd)
        self.getGMSInstallStatus(specified_version)

    def installImage(self):
        """
        Upgrade appliance with specific image version using CLI.
        """
        self.step.genInfo("Image '%s' will be installed." % self.image)
        for i, sess in enumerate(self.spsessions):
            self.step.genInfo(
                # sess.execute("image upgrade http://hq-img-srv/builds/latest/image-%s.img" % self.image))
                sess.execute("image upgrade http://hq-img-srv/builds/releases/%s/image-%s.zip" % (self.image, self.image)))
            self.step.genInfo("Wait for a few minutes.")
            result = session.waitForAppliancesToReboot([self.spsessions[i]], unreachableTimeout=300, rebootTimeout=300)
            if not result:
                self.step.genInfo(
                    "Upgrade was failed for this reason: %s." % sess.execute("show image status"))
            assert_true(result)
            time.sleep(180)

    def installGMS(self):
        """
        Upgrade orchestrator with specified version using cmd
        """
        self.step.genStep("Install Orchestrator with version %s using cmd." % self.final_version_gms)
        cmd = "sshpass -p <set-gms-root-password> ssh root@%s /root/dailyupdate.sh -d -v %s >/dev/null" % (self.gms_host['mgmt_addr'], self.final_version_gms)
        os.system(cmd)

    def getGMSInstallStatus(self, version):
        for i in range(10):
            self.step.genInfo("==============Try %s===============" % int(i + 1))
            self.step.genInfo("Wait for 30 seconds.")
            time.sleep(30)
            response = self.gmssession.execute("/home/gms/gms/gmsadmin status")
            self.step.genInfo(response)
            act_version = GmsTestGlobals.getGMSVersion()
            if version in act_version or "GMS Server is up and servicing requests." in response:
                return True
            else:
                continue
        return False

    def verifyAppDefinitionMigratedOnGMS(self):
        pass

    def before(self):
        pass

    def after(self):
        pass

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.deleteAppDefinition()
            self.after()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

