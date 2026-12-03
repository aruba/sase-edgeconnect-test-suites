from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import UpgradeAppliance
import appliancehelper
import re
import urllib.request, urllib.parse, urllib.error

class SystemUpgradeOptPoliciesTrafficNetworkMemoryTemp(object):
    """
    Steps of this template:
    1. Start with version Mx on Ecorg Appliance SP1
    2. Carry out "reboot empty-db" on the appliance
    3. Configure the appliances in Inline Router Mode
    4. Create tunnels to remote SP2 appliance
    5. Configure Optimization Policies->Network Memory
    6. Send traffic and verify traffic
    7. Upgrade both SP1 & SP2 to version Nx
    8. Verify tunnels up and Optimation rules.
    9. Send traffic and verify traffic
    10. Repeat the above test using the upgrade path N to Nx.
    author: ytan

    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        # self.prev_version = ['7.3']
        # self.next_version = ['8.1']
        self.opt = {}
        self.opt['Map Name'] = 'map1'
        self.opt['Priority in Map'] = '10'
        self.opt['Network Memory'] = 'Maximize Reduction'
        self.opt['CIFS Acceleration Configured'] = 'Yes'
        self.opt['Payload Compression'] = 'Yes'

    # Overload the 'init' method to initialize appliance variable
    def init_sps(self):
        self.spa = "a"
        self.spb = "b"

    def __getCurrentVersion(self, spsession):
        """
        Get current appliance version.
        """
        response = spsession.execute("show version")
        version = re.findall(r'[VXOA|ECOS] ([0-9\._]+)', response)[0]
        self.step.genInfo("Current version: %s." % version)
        return version

    def configureDeloyment(self):
        ips = [[self.tb_para["SP1_APPIP"], self.tb_para["WANEM_DPIP1"], self.tb_para["SP3_APPIP"], self.tb_para["WANEM2_DPIP1"], self.tb_para["vxa-lan0-ip"], self.tb_para["vxa-lan1-ip"]],
               [self.tb_para["SP2_APPIP"], self.tb_para["WANEM_DPIP2"], self.tb_para["SP4_APPIP"], self.tb_para["WANEM2_DPIP2"], self.tb_para["vxb-lan0-ip"], self.tb_para["vxb-lan1-ip"]]]
        for i in range(len(ips)):
            json_data = {
              "sysConfig": {
                "mode": "router",
                "bonding": False,
                "tenG": False,
                "maxBW": 4000,
                "useMgmt0": False,
                "propagateLinkDown": False,
                "singleBridge": False,
                "inline": True
              },
              "modeIfs": [
                {
                  "devNum": "rtr0",
                  "ifName": "wan0",
                  "applianceIPs": [
                    {
                      "ip": ips[i][0],
                      "mask": 24,
                      "subif": "0",
                      "wanNexthop": ips[i][1],
                      "wanSide": True,
                      "maxBW": {"outbound": "2000"},
                      "lanSide": False,
                      "dhcp": False,
                      "harden": False
                    }
                  ]
                },
                {
                  "devNum": "rtr1",
                  "ifName": "wan1",
                  "applianceIPs": [
                    {
                      "ip": ips[i][2],
                      "mask": 24,
                      "subif": "0",
                      "wanNexthop": ips[i][3],
                      "wanSide": True,
                      "maxBW": {"outbound": "2000"},
                      "lanSide": False,
                      "dhcp": False,
                      "harden": False
                    }
                  ]
                },
                {
                  "devNum": "rtr2",
                  "ifName": "lan0",
                  "applianceIPs": [
                    {
                      "ip": ips[i][4],
                      "mask": 24,
                      "subif": "0",
                      "wanNexthop": "",
                      "wanSide": False,
                      "lanSide": True,
                      "dhcp": False,
                      "harden": False
                    }
                  ]
                },
                {
                  "devNum": "rtr3",
                  "ifName": "lan1",
                  "applianceIPs": [
                    {
                      "ip": ips[i][5],
                      "mask": 24,
                      "subif": "0",
                      "wanNexthop": "",
                      "wanSide": False,
                      "lanSide": True,
                      "dhcp": False,
                      "harden": False
                    }
                  ]
                }
              ],
              "dpRoutes": []
            }
            ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[i])
            self.step.genInfo(ret)

        self.__reboot_appliance()

        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = []
        for i in range(len(self.sps)):
            for j in range(30):
                login_failed = False
                try:
                    spsession = ApplianceSession(self.sps[i])
                except Exception as e:
                    login_failed = True

                if not login_failed:
                    self.spsessions.append(spsession)
                    break
                else:
                    self.step.genInfo("Login failed, Try again: %d" % j)
                    time.sleep(10)

    def verifyFlow(self):
        """
        Send and verify TCP flow .
        """
        configLocalSubnetsSharing(self.spsessions[0], status="enable", side='both')
        configLocalSubnetsSharing(self.spsessions[1], status="enable", side='both')
        time.sleep(10)
        for port in self.app_ports.values():
            sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], [port])

            self.step.genStep("Sleep 10 seconds for flow to go into stable.")
            time.sleep(10)

            self.step.genStep("Verify flow count should be 1.")
            assert_true(self.fCli.verifyFlowsCount(self.spsessions[0], 1, ports=[str(port)]))

            if len(self.opt) > 0:
                self.step.genStep("Get flow details - Optimization section.")

                try_times = 1
                details = None
                while (try_times < 10):
                    try:
                        details = self.getFlowDetailRest(val=str(port))
                        if "Optimization" in list(details['General'].keys()):
                            details = details['General']['Optimization']
                        if "Optimization" in list(details.keys()):
                            details = details['Optimization']['Optimization']
                    except (urllib.error.HTTPError, urllib.error.URLError) as e:
                        self.step.genInfo(
                            'getFlowDetailRest failed with error. Tried %d times.' % (try_times))
                        try_times += 1
                        time.sleep(5)
                        continue
                    break

                self.step.genStep("Verify option values are correct.")
                for opt_key, opt_value in self.opt.items():
                    assert_true(details[opt_key] == opt_value)

            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            time.sleep(2)

    def configRules(self):
        """
        Configure ACL, Route Policy, Optimization Policy, QoS Policy rules using CLI.
        """
        self.step.genInfo("Add Opt Policies.")
        deleteOptPolicies(self.spsessions[0])
        deleteOptPolicies(self.spsessions[1])

        self.spsessions[0].execute("opt-map map1 10 match protocol tcp any-ipv4 any-ipv4 any 445 dscp any vlan any")
        self.spsessions[0].execute("opt-map map1 10 set protocol-specific cifs network-memory max-reduction payload enable header enable tcp enable")
        self.spsessions[0].execute("write memory")

        self.spsessions[1].execute("opt-map map1 10 match protocol tcp any-ipv4 any-ipv4 445 any dscp any vlan any")
        self.spsessions[1].execute("opt-map map1 10 set protocol-specific cifs network-memory max-reduction payload enable header enable tcp enable")
        self.spsessions[1].execute("write memory")

    def verifyRules(self):
        """
        Verify configured Opt Map still exist.
        """
        self.step.genInfo("Verify Opt Policy rule exists.")
        response = self.spsessions[0].execute("show opt-map map1 10")
        assert_true("cifs" in response and "max-reduction" in response)

        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.init_sps()
        # Nodes info for both appliances
        self.sps = [dict(ApMgmGlobals.getApplianceByIndex(self.spa)), dict(ApMgmGlobals.getApplianceByIndex(self.spb))]
        # CLI Sessions for both appliances
        self.tb = GmsTestGlobals.getTestbed().name
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tCli = TunnelsCli()
        self.fCli = FlowsCli()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.wanIPs = []
        self.app_ports = {"cifs": 445}
        self.orig_version = ApMgmGlobals.getApVer()
        self.image_url = "http://mi3/builds/latest/image-%s.img"
        self.tgs = createSpecificTgInfos(["tga", "tgb"])
        self.wanemsession0 = createWanemCliSession(0)
        self.wanemsession1 = createWanemCliSession(1)
        self.wanemsession0.execute("service dhcpd stop")
        self.wanemsession1.execute("service dhcpd stop")
        self.init()

        self.beyond82 = compareApplianceVersion(ApplianceSession(ApMgmGlobals.getAppliance()), '8.2')
        self.beyond83 = compareApplianceVersion(ApplianceSession(ApMgmGlobals.getAppliance()), '8.3')
        if self.beyond83:
            self.step.genInfo("Current version is 8.3, So change to 8.1/8.2 > 8.3")
            self.prev_version = ['8.1', '8.2']
            self.next_version = [self.orig_version, self.orig_version]
        elif self.beyond82:
            self.step.genInfo("Current version is 8.2, So change to 8.0/8.1 > 8.2")
            self.prev_version = ['8.0', '8.1']
            self.next_version = [self.orig_version, self.orig_version]
        else:
            self.prev_version = ['8.0']
            self.next_version = ['8.1']

    def installAppliance(self, version):
        self.image_url = "http://hq-img-srv/builds/releases/%s/image-%s.zip"
        for i in [0,1]:
            image_url = self.image_url % (version, version)
            UpgradeAppliance.upgrade_func(self.spsessions[i], version, image_url)

    def systemUpgradeOptPoliciesTrafficNetworkMemoryTemp(self):
        for i in range(len(self.prev_version)):
            self.mx_version = self.prev_version[i]
            self.nx_version = self.next_version[i]

            self.step.genStep("Start to testing from %s to %s......" % (self.mx_version, self.nx_version))

            self.step.genStep("Install Mx on spa/spb.")
            if not self.__getCurrentVersion(self.spsessions[0]).startswith(self.mx_version) or not self.__getCurrentVersion(self.spsessions[1]).startswith(self.mx_version):
                latest_release_version = self.__getLatestReleaseImageVersion(self.mx_version)
                self.installAppliance(latest_release_version)

                self.__reboot_appliance()

                list(map(lambda x: x.close(), self.spsessions))
                self.spsessions = [ApplianceSession(x) for x in self.sps]

                self.step.genStep("Verify appliance is installed correctly.")
                assert_true(latest_release_version in self.__getCurrentVersion(self.spsessions[0]))

            if self.mx_version.startswith("7.3") or self.mx_version.startswith("8.0"):
                # self.step.genStep("Carry out 'reboot empty-db' on the appliances")
                try:
                    self.spsessions[0].execute('reboot empty-db')
                    self.spsessions[1].execute('reboot empty-db')
                except Exception as e:
                    self.step.genWarning("Exception: %s" % e)
                finally:
                    session.waitForAppliancesToReboot(self.spsessions)

                time.sleep(30)

                list(map(lambda x: x.close(), self.spsessions))
                self.spsessions = [ApplianceSession(x) for x in self.sps]

                if self.mx_version.startswith("7.3"):
                    cmds = [x for x in self.tgs[0]['init_script'].split('\r\n') if x.startswith('hostname') or x.startswith(
                        'interface') or x.startswith('license') or x.startswith(
                        'web') or x.startswith('no')]
                    list(map(lambda x: self.spsessions[0].execute(x), cmds))

                    cmds = [x for x in self.tgs[1]['init_script'].split('\r\n') if x.startswith('hostname') or x.startswith(
                        'interface') or x.startswith('license') or x.startswith(
                        'web') or x.startswith('no')]
                    list(map(lambda x: self.spsessions[1].execute(x), cmds))
                else:
                    cmds = [x for x in self.sps[0]['init_script'].split('\r\n') if x.startswith('hostname') or x.startswith(
                        'interface') or x.startswith('iflabel') or x.startswith('license') or x.startswith(
                        'web') or x.startswith('no')]
                    list(map(lambda x: self.spsessions[0].execute(x), cmds))

                    cmds = [x for x in self.sps[1]['init_script'].split('\r\n') if x.startswith('hostname') or x.startswith(
                        'interface') or x.startswith('iflabel') or x.startswith('license') or x.startswith(
                        'web') or x.startswith('no')]
                    list(map(lambda x: self.spsessions[1].execute(x), cmds))

                for spsession in self.spsessions:
                    spsession.execute('wr m')
                    spsession.execute('reboot')

                result = session.waitForAppliancesToReboot(self.spsessions, unreachableTimeout=300, rebootTimeout=300)
                time.sleep(10)
                list(map(lambda x: x.close(), self.spsessions))
                self.spsessions = [ApplianceSession(x) for x in self.sps]
                self.step.genStep("Configure the appliances in Inline Router Mode")

                #Run on dual inline-router mode
                self.configureDeloyment()

            self.step.genStep("Create tunnels between the two appliances on Wan0/Wan1 interfaces")
            self.wanIPs = [[self.tb_para['SP1_APPIP'], self.tb_para['SP2_APPIP']],
                           [self.tb_para['SP3_APPIP'], self.tb_para['SP4_APPIP']]]

            deleteTunnel(self.spsessions)
            self.tunnels = []
            for i, wanIP in enumerate(self.wanIPs):
                tunnel_a = "%s_to_%s_%s" % (self.sps[0]['name'], self.sps[1]['name'], i)
                tunnel_b = "%s_to_%s_%s" % (self.sps[1]['name'], self.sps[0]['name'], i)
                self.tunnels.append([tunnel_a, tunnel_b])
                self.spsessions[0].execute("interface tunnel %s create %s %s 32 auto udp" % (tunnel_a, wanIP[0], wanIP[1]))
                self.spsessions[0].execute("interface tunnel %s admin up" % tunnel_a)
                self.spsessions[1].execute("interface tunnel %s create %s %s 32 auto udp" % (tunnel_b, wanIP[1], wanIP[0]))
                self.spsessions[1].execute("interface tunnel %s admin up" % tunnel_b)

            self.step.genStep("Verify tunnel(s) is up.")
            for tunnel in self.tunnels:
                assert_true(self.tCli.verifyTunnelUp(self.spsessions[0], tunnel[0]))

            self.step.genInfo("Sleep 15 seconds.")
            time.sleep(15)

            self.step.genStep("Configure Optimization Policies -> Network Memory")
            self.configRules()

            if self.mx_version.startswith("7.3"):
                self.__configBW()

            self.step.genStep("Run CIFS traffic; and verify that traffic is optimized")
            self.verifyFlow()

            self.step.genStep("Upgrade the appliances to version Nx")
            self.image = appliancehelper.getLatestImageVersion(self.nx_version)

            location = "http://hq-img-srv/builds/latest/image-%s.img" % self.image
            self.__update_image_cli(location)

            self.__reboot_appliance()

            list(map(lambda x: x.close(), self.spsessions))
            self.spsessions = [ApplianceSession(x) for x in self.sps]

            self.step.genStep("Verify appliance is installed correctly.")
            assert_true(self.nx_version in self.__getCurrentVersion(self.spsessions[0]))
            assert_true(self.nx_version in self.__getCurrentVersion(self.spsessions[1]))

            self.step.genStep("Verify tunnels are up and there is no degradation in Network Latency, Compression, and Data throughput")
            for tunnel in self.tunnels:
                assert_true(self.tCli.verifyTunnelUp(self.spsessions[0], tunnel[0]))

            self.verifyRules()

            self.step.genStep("Verify that traffic flow as per the above mentioned criteria")
            self.verifyFlow()

    def __configBW(self):
        cmds = [x for x in self.spsessions[0].execute('show running-config').splitlines() if 'system router' in x and "wan" in x and "outbound-max-bw" in x]
        for i in range(len(cmds)):
            self.spsessions[0].execute('%s 2000' % ' '.join(cmds[i].split()[:6]))

    def __update_image_cli(self, location):
        retVal = 0
        # image boot next
        self.spsessions[0].execute('boot system next')
        self.spsessions[1].execute('boot system next')
        time.sleep(5)

        cliCmd = 'image install {}'.format(location)
        cliRet = self.spsessions[0].execute(cliCmd)
        # check if the image "in progress"
        if "in progress" in cliRet:
            self.step.genStep('Download and Install in progress')

        cliRet = self.spsessions[1].execute(cliCmd)
        # check if the image "in progress"
        if "in progress" in cliRet:
            self.step.genStep('Download and Install in progress')

        self.step.genStep('Wait 15 seconds to check if download is happening')
        time.sleep(5)
        # Fixme, test should stop if no Download is detected as if image name is wrong
        cnt = 0
        while cnt < 20:
            cliRet = self.spsessions[0].execute('show image status')
            cnt += 1
            if '100%' in cliRet:
                if cnt > 0:
                    self.step.genStep('Download done')
                    retVal += 1
                break
            else:
                self.step.genStep('Download status check attempt {0}'.format(cnt))
            time.sleep(10)
        time.sleep(20)

        return retVal

    def __reboot_appliance(self):
        # reboot
        self.spsessions[0].execute('wr m')
        self.spsessions[0].execute('reboot')
        self.spsessions[1].execute('wr m')
        self.spsessions[1].execute('reboot')
        session.waitForAppliancesToReboot(self.spsessions)
        time.sleep(50)

    def __getVersionRegExString(self):
        return "\d+\.\d+\.\d+\.\d+_\d+[p]?"

    def __getLatestReleaseImageVersion(self, branch):
        ''' This method gets the latest build vertime.sleep(3)sion for a specified branch
            It assumes that builds are located at labtools.
            Branch is major and minor revision separated by .
            For example, branch can be "5.2" or "0.0" or "trunk"

        '''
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
            prefix = "0.0.0.0"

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

    def removeAdditions(self):
        for sess in self.spsessions:
            sess.execute("no system router rtr_lan0")
            sess.execute("no system router rtr_lan1")
            sess.execute("no system router rtr_wan0")
            sess.execute("no system router rtr_wan1")

    def tearDown(self):
        try:
            # self.step.genStep('Restore all appliances to the original version.')
            # UpgradeAppliance.main(['', '-t', self.tb, '-b', self.orig_version])
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
            closeWanemCliSession(self.wanemsession0)
            closeWanemCliSession(self.wanemsession1)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
