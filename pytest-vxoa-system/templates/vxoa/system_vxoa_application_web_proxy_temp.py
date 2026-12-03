import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


class SystemVxoaAppWebProxyTemp(FlowsHelpers, TestCase):
    """
    Steps of this template:
    1. Create overlay
    2. Enable http(s) snooping
    3. Send traffic
    4. Verify flow: Stats-Web Proxy Detected

    author: Roxanne
    """
    #Overload the 'init' method to initialize or change variable
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['tga', 'tgb', 'tga2'])
        self.tga = self.tgs_info[0]  # Traffic Client A
        self.tgb = self.tgs_info[1]  # Traffic Server B
        self.tga2 = self.tgs_info[2]  # Traffic Client A2
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsession = createWanemCliSession()
        self.gmsrest = GmsRest()
        self.fCli = FlowsCli()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.localproxyhost = self.tga['datapath_ip']  # tga as local proxy server, tga-eth1
        self.localproxyport = "8888"
        self.webproxyhost =(lab_credentials.get('ip_1348')) # wanem1 as web proxy server, wanem1-eth2
        self.webproxyport = "3128"
        self.local_app = self.drive_data['application'][0]
        if compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0388'))):
            self.local_app = self.drive_data['application'][0]
        self.web_app = self.drive_data['application'][1]
        self.local_domain = self.drive_data['domain'][0]
        self.web_domain = self.drive_data['domain'][1]
        self.acl_name = "acltest"
        self.overlay_name = "overlay_vxa_vxb"
        self.beyond819 = compareApplianceVersion(self.spsessions[0], "8.1.9")
        self.beyond818 = compareApplianceVersion(self.spsessions[0], "8.1.8")
        self.beyond8193 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0358')))
        self.beyond8196 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0361')))
        self.init()

        if self.beyond8193:
            self.__enforceOverlay()
        self.__enableSubnetSharingAndAddLocal()
        self.configLabelsOnSP()
        self.configRoute()
        self.startProxyStatus()

    def __enforceOverlay(self, status='false'):
        self.step.genStep("Enforce overlay(maintain end-to-end mapping): %s" % status)
        enforce_overlay = {"enforce_overlay": '%s' % status}
        self.indexes = ['a', 'b']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, enforce_overlay, x), self.indexes))

    def configPolicy(self):
        self.configACLPolicy()
        self.configOverlay()

    def configRoute(self):
        self.tga['tgsess'].execute(("ip route delete default via " + lab_credentials.get('ip_0499') + " dev eth0"))
        self.tga['tgsess'].execute(("ip route add default via " + lab_credentials.get('ip_1343') + " dev eth1"))
        self.tgb['tgsess'].execute(("ip route add " + lab_credentials.get('ip_1347') + "/24 via " + lab_credentials.get('ip_1356') + " dev eth1"))

    def restoreRoute(self):
        self.tga['tgsess'].execute(("ip route delete default via " + lab_credentials.get('ip_1343') + " dev eth1"))
        self.tga['tgsess'].execute(("ip route add default via " + lab_credentials.get('ip_0499') + " dev eth0"))

    def before(self):
        self.enableHttpSnooping()

    def after(self):
        pass

    def getTunnelName(self):
        ret = self.spsessions[1].execute('show tunnel %s' % self.pt_tunnel)
        tunnel_name = re.findall(r'Tunnel %s\((.*)state' % self.pt_tunnel, ret)[0].split(")")[0]
        return tunnel_name

    def configACLPolicy(self):
        self.deleteAllACLPolicies()
        for i, sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s" % (self.acl_name, app))
            sess.execute('access-list %s 10 permit matchstr any' % self.acl_name)
        time.sleep(3)

    def deleteAllACLPolicies(self):
        for i, sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
            self.step.genStep('Delete ACL policy on appliance %s' % app)
            response = sess.execute("show access-list")
            acl = re.findall(r'ACL (.*) configuration', response)
            list(map(lambda x: sess.execute("no access-list %s" % x), acl))

    def __enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet": {"self": True, "add_local_lan": True, "add_local_wan": True}}
        self.indexes = ['a', 'b']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.indexes))

    def configLabelsOnSP(self):
        self.step.genStep('Configure Interface labels on appliances')
        for i, sess in enumerate(self.spsessions):
            script = self.sps[i]['init_script'].split('\r\n')
            create_cmd = [x for x in script if 'system router' in x and 'outbound-max-bw' in x]
            self.step.genInfo('create_cmd are %s' % create_cmd)
            route_name_lan = [create_cmd[0].split()[2], create_cmd[1].split()[2]]
            route_name_wan = [create_cmd[2].split()[2], create_cmd[3].split()[2]]
            # rtr1-lan0, rtr2-lan1, rtr3-wan0, rtr4-wan1
            lan_ips = [create_cmd[0].split()[4], create_cmd[1].split()[4]]
            wan_ips = [create_cmd[2].split()[4], create_cmd[3].split()[4]]
            for j in range(2):
                sess.execute("system router %s ip %s label %s" % (
                    route_name_lan[j], lan_ips[j], self.lan_labels[self.drive_data['lan_labels'][0]]))
            sess.execute("system router %s ip %s label %s" % (
                route_name_wan[0], wan_ips[0], self.wan_labels[self.drive_data['wan_labels'][0]]))
            sess.execute("system router %s ip %s label %s" % (
                route_name_wan[1], wan_ips[1], self.wan_labels[self.drive_data['wan_labels'][1]]))

    def configOverlay(self):
        deleteTunnel(self.spsessions)
        self.step.genStep("Add a new overlay '%s' and apply it to appliances." % self.overlay_name)
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]],self.wan_labels[self.drive_data['wan_labels'][1]]],
                             "backup": []},
                "overlayFallbackOption": "1"
                }
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)

        self.step.genStep("Verify overlay(count:1)/underlay(count:1) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=2)

    def sendTrafficThroughLocalProxyServer(self, isLocal=True):
        self.step.genStep("Send http flow")
        if isLocal:
            self.tgb['tgsess'].execute('nohup curl --limit-rate 10B -x %s:%s %s -k &' % (self.localproxyhost, self.localproxyport, self.local_domain))
            self.step.genInfo('curl --limit-rate 10B -x %s:%s %s' % (self.localproxyhost, self.localproxyport, self.local_domain))
            # command: 'curl -x <redacted-ip>:3128 www.baidu.com'
        else:
            self.tgb['tgsess'].execute('nohup curl --limit-rate 10B -x %s:%s %s -k &' % (self.webproxyhost, self.webproxyport, self.web_domain))
            self.step.genInfo('curl --limit-rate 10B -x %s:%s %s' % (self.webproxyhost, self.webproxyport, self.web_domain))
        time.sleep(3)

    def clearFlows(self):
        self.spsessions[0].execute('active-flows reset-all')
        self.spsessions[1].execute('active-flows reset-all')
        time.sleep(3)

    def checkProxyIPAddressTable(self):
        if self.beyond818:
            for i, sess in enumerate(self.spsessions):
                app = 'A'
                if i != 0:
                    app = 'B'
                self.step.genStep('Check proxy-ip-address table on appliance %s' % app)
                response = sess.execute("show proxy-ip-addresses")
                assert_true(self.localproxyhost in response)
                if app == 'B':
                    assert_true(self.webproxyhost in response)

    def clearProxyAddress(self):
        for i, sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
            self.step.genStep('Clear proxy-ip-address table on appliance %s' % app)
            sess.execute("clear proxy-ip-addresses")
            response = sess.execute("show proxy-ip-addresses")
            assert_true(self.localproxyhost not in response)
            assert_true(self.webproxyhost not in response)

    def checkProxyIPAddressEmpty(self):
        for i, sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
            self.step.genStep('Check proxy-ip-address table is empty on appliance %s' % app)
            response = sess.execute("show proxy-ip-addresses")
            # assert response is empty
            count = len(response.splitlines())
            self.step.genInfo(count)
            assert_true(len(response.splitlines()) == 4)

    def enableHttpSnooping(self, enable=True):
        action = "enable" if enable else "disable"
        self.step.genStep('Enable/Disable Http(s)Snooping')
        self.spsessions[0].execute('dns cache http %s' % action)
        self.spsessions[1].execute('dns cache http %s' % action)
        time.sleep(5)

    def startProxyStatus(self):
        self.wanemsession.execute("service squid stop")
        time.sleep(5)
        self.wanemsession.execute("service squid start")

        self.wanemsession.execute("service https stop")
        time.sleep(5)
        self.wanemsession.execute("service https start")

        self.tga['tgsess'].execute("service tinyproxy stop")
        time.sleep(5)
        self.tga['tgsess'].execute("service tinyproxy start")

    def systemVxoaAppWebProxyTemp(self):
        self.configPolicy()
        self.before()
        self.clearFlows()
        time.sleep(60)
        self.sendTrafficThroughLocalProxyServer()
        self.verifyFlow(self.local_app, self.localproxyhost, self.localproxyport, self.sps[1], True, True)
        self.abortTraffic()

        self.sendTrafficThroughLocalProxyServer(False)
        self.verifyFlow(self.web_app, self.webproxyhost, self.webproxyport, self.sps[1], True, True)

        self.abortTraffic()

        self.checkProxyIPAddressTable()

    def verifyFlow(self, exp_application, dst_ip, port, sp, enableSnooping=True, useProxy=True):
        details = self.getFlowDetailRest(self.tgb['datapath_ip'], dst_ip, port, exp_application, sp)
        if details != {}:
            if 'Priority in Map (ACL)' in details['General']['Route']:
                act_priority = details['General']['Route']['Priority in Map (ACL)']
            else:
                act_priority = details['General']['Route']['Priority in Map']

            self.step.genInfo(
                "Verify flow details-Priority in Map: Actual: %s, Expected: include 20000 or 20001." % act_priority)
            assert_true("20000" or "20001" in act_priority)

            if self.beyond818:
                act_detected = details['General']['Stats']['Web Proxy Detected']
                if enableSnooping and useProxy:
                    self.step.genInfo(
                        "Verify flow details-Web Proxy Detected: Actual: %s, Expected: %s." % (act_detected, 'Yes'))
                    assert_equal(act_detected, 'Yes')
                else:
                    self.step.genInfo(
                        "Verify flow details-Web Proxy Detected: Actual: %s, Expected: %s." % (act_detected, 'No'))
                    assert_equal(act_detected, 'No')

    def getFlowDetailRest(self, src_ip, dst_ip, port, app, sp):
        time.sleep(5)
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s, app: %s)." % (src_ip, dst_ip, port, app))
        for i in range(10):
            flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
            self.step.genInfo(flows)
            result = [x for x in flows if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]]) and app in x[3]]
            self.step.genInfo(result)
            if result == []:
                flows = applianceGetBySp(RestURL.FLOWS_S2, sp)['flows']
                result = [x for x in flows if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted(
                    [x[9], x[16]]) and app in x[3]]
                self.step.genInfo(result)
            if result != []:
                flow = result[0]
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
                                    details[tab][sec][str(key).strip()] = ' '.join(
                                        str(dtl[key]).replace('<br>', ' ').split())
                self.step.genInfo("Flow Detail Rest info: %s" % details)
                return details
            else:
                time.sleep(5)

    def getFlowDetailRestAll(self, src_ip, dst_ip, port, app, sp,no_of_flows=1):
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s, app: %s)." % (src_ip, dst_ip, port, app))
        for i in range (0,10):
            flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
            self.step.genInfo(flows)
            flowsAll = \
                [x for x in flows if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])
                             and app == x[3]]
            if flowsAll==[] or len(flowsAll) < no_of_flows:
                flows = applianceGetBySp(RestURL.FLOWS_S2, sp)['flows']
                flowsAll = \
                    [x for x in flows if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])
                                  and app == x[3]]
            if len(flowsAll)>=no_of_flows:
                break
            else:
                time.sleep(5)
        self.flowdetailAll = []
        for flow in flowsAll:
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
                                details[tab][sec][str(key).strip()] = ' '.join(
                                    str(dtl[key]).replace('<br>', ' ').split())
            self.step.genInfo("Flow Detail Rest info: %s" % details)
            self.flowdetailAll.append(details)
        return self.flowdetailAll

    def abortTraffic(self):
        self.step.genStep('abort http flow')
        self.tgb['tgsess'].execute("killall curl")

    def namedServiceStart(self):
        for tg in [self.tga, self.tga2, self.tgb]:
            self.step.genInfo("Restarting DNS service on %s " % tg['name'])
            result = tg['tgsess'].execute("service named restart")
            time.sleep(5)
            self.step.genInfo(result)
            service_status = tg['tgsess'].execute("service named status")
            self.step.genInfo("DNS service status is -- \n\n %s \n\n" % service_status)
            assert_true("active (running)" in service_status)

    def squidProxyEnable(self, start=True):
        self.step.genInfo("Squid proxy service request set to  %s  | Start-True, Stop-False" % start)
        if start:
            result = self.tga2['tgsess'].execute("service squid start")
        else:
            result = self.tga2['tgsess'].execute("service squid stop")
        time.sleep(5)
        self.step.genInfo(result)
        service_status = self.tga2['tgsess'].execute("service squid status")
        self.step.genInfo("Squid proxy service status is -- \n\n %s \n\n" % service_status)

    def take_backup_of_resolv_conf(self, backup=True):
        for tg in [self.tga, self.tgb, self.tga2]:
            if backup:
                self.step.genInfo("take backup of /etc/resolv files on %s " % tg['name'])
                result = tg['tgsess'].execute("yes | mv /etc/resolv.conf /etc/resolv.conf_bkp_TE_1242")
            else:
                self.step.genInfo("Restore backed up /etc/resolv files on %s " % tg['name'])
                result = tg['tgsess'].execute("yes | mv /etc/resolv.conf_bkp_TE_1242 /etc/resolv.conf ")
                result3 = tg['tgsess'].execute("cat /etc/resolv.conf")
                self.step.genInfo(result3)
            self.step.genInfo(result)
            self.step.genInfo(" checking resolv.conf on %s \n" % tg['name'])
            result2 = tg['tgsess'].execute("ls -lrt /etc/resolv.conf*")
            self.step.genInfo(result2)

    def take_backup_of_webserver_files(self, tg, src_filename, dst_filename, list_location, backup=True):
        if backup:
            self.step.genInfo("Take backup of %s files on %s " % (src_filename, tg['name']))
            # result = self.tga['tgsess'].execute("yes | mv /etc/resolv.conf /etc/resolv.conf_bkp_TE_1242")
            result = self.tga['tgsess'].execute("yes | mv " + src_filename + " " + dst_filename)
        else:
            self.step.genInfo("Restore backup of %s files on %s " % (src_filename, tg['name']))
            # result = tg['tgsess'].execute("yes | mv /etc/resolv.conf_bkp_TE_1242 /etc/resolv.conf ")
            result = self.tga['tgsess'].execute("yes | mv " + src_filename + " " + dst_filename)
            result3 = tg['tgsess'].execute("cat " + list_location)
            self.step.genInfo(result3)
            self.named_file_permission()
        self.step.genInfo(result)
        self.step.genInfo(" checking %s on %s \n" % (list_location, tg['name']))
        result2 = tg['tgsess'].execute("ls -lrt " + list_location + "* ")
        self.step.genInfo(result2)


    def named_file_permission(self):
        for file in (self.webserver_original_files[1],self.webserver_original_files[2]):
            self.step.genInfo("change permisions of named services files %s to 644" %file)
            self.step.genInfo("chmod 644 %s" %file)
            result = self.tga['tgsess'].execute("chmod 644 " +file)
            self.step.genInfo(result)
            self.step.genInfo("cls -lrt  %s" %file)
            result = self.tga['tgsess'].execute("ls -lrt  " +file)
            self.step.genInfo(result)

    def copy_files(self, file, username, password, server_ip, dst_path):
        scp_cmd = 'sshpass -p %s scp -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no ' % password
        self.step.genInfo('Copying file %s to host %s !' % (file.split("/")[-1], server_ip))
        count = 0
        while count <= 2:
            res = os.system(scp_cmd + '%s  %s@%s:%s' % (file, username, server_ip, dst_path))
            # res = os.system(scp_cmd + os.path.dirname(os.path.abspath(__file__)) + '/%s  %s@%s:%s' % (
            # file, username, server_ip, dst_path))
            if not res:
                self.step.genInfo('Copying file %s to host %s done!' % (file.split("/")[-1], server_ip))
                return 1
            else:
                self.step.genWarning(
                    "ERROR: File %s could not be copied to host %s | Iteration %s " % (
                    file.split("/")[-1], server_ip, count))
                time.sleep(2)
                count += 1
    def createDeleteDomainName(self,domain,uda_name,descr=" ",priority=100,status=False,delete=False):
        """:
        Create/Delete Application Definition based on a Domain Names
        """
        self.step.genStep("Add/Delete the new application definition with type Domain Name.")
        domain_name_data = {
            "appType":"3",
            "domain":domain,
            "name":uda_name,
            "description":descr,
            "priority":priority,
            "disabled":status,
            "monitor":False
        }
        if delete == False:
            postGmsRestSession(GmsRestURL.APP_DEFINITION_DOMAIN_NAME_POST2,domain_name_data)
        else :
            domain_name_data= {"domain":domain}
            postGmsRestSession(GmsRestURL.APP_DEFINITION_DOMAIN_NAME_DELETE2,domain_name_data)

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.after()
            self.abortTraffic()
            self.restoreRoute()
            self.deleteAllACLPolicies()
            self.clearProxyAddress()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            closeWanemCliSession(self.wanemsession)
            clearAllTgInfos(self.tgs_info)
            if self.beyond8193:
                self.__enforceOverlay('true')
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
