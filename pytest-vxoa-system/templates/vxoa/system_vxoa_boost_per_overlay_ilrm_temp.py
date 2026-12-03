import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp

class SystemVxoaBoostPerOverlayIlrmTemp(SystemVxoaTemp):
    """
    Steps of this template:
    1. Create overlay on gms
    2. Apply overlay to appliance
    3. Send traffic and verify traffic
    author: ytan
    """
    #Overload the 'init' method to initialize appliance variable
    def init_sps(self):
        self.spa = None
        self.spb = None

    #Overload the 'init' method to initialize variable
    def init(self):
        pass

    #Overlay the 'before' method to do some pre-setup
    def before(self):
        pass
    
    #Overload the 'after' method to exeucte steps after testing
    def after(self):
        pass
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.init_sps()
        # Nodes info for both appliances
        self.sps = [dict(ApMgmGlobals.getApplianceByIndex(self.spa)), dict(ApMgmGlobals.getApplianceByIndex(self.spb))]
        # CLI Sessions for both appliances
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = [None, None]
        self.tCli = TunnelsCli()
        self.fCli = FlowsCli()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.flow_test = {}
        self.ol_id = None
        self.ol = None
        self.isBoost = True
        self.ips = [self.tb_para['tga1-eth1'], self.tb_para['tga2-eth1'], self.tb_para['tgb1-eth1'], self.tb_para['tgb2-eth1']]
        self.port = self.drive_data['port']
        #self.restoreLabels()
        configLocalSubnetsSharing(self.spsessions[0], status="enable", side='both')
        configLocalSubnetsSharing(self.spsessions[1], status="enable", side='both')
        self.beyond8210 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0368')))
        self.beyond8300 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0369')))
        try:
            self.gmsrest = GmsRest()
        except Exception as e:
            logging.info("error is %s" %e)
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        #self.gmsrest.renameInterfaceLabels()
        self.init()

    def add_Apply_Overlay(self):
        self.step.genStep("Delete all tunnels.")
        deleteTunnel(self.spsessions)
        self.step.genStep("Delete all route policies.")
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        self.ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' with Boost License set to %s and apply it to appliances." % (self.ol, self.isBoost))
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()

        self.step.genStep("Add acl on both appliances.")
        self.acl_name = genRandomChar("alphabet", 8)
        for spsession in self.spsessions:
            spsession.execute('no access-list %s 10' % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        data = {"name": self.ol, "match": {"acl": self.acl_name},
                'boostTraffic': self.isBoost,
                "overlayFallbackOption": 2,
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [wan_labels[self.drive_data['wan_labels'][1]]]}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=3, loops=40, interval=20)
        self.step.genStep("Wait for 60 secs.")
        time.sleep(60)

    def systemVxoaBoostPerOverlayIlrmTemp(self):
        self.add_Apply_Overlay()

        self.before()

        if len(self.flow_test) > 0:
            pingAbort(self.tgs[0])
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])

            for flow_type,flow_value in  self.flow_test.items():
                self.send_Verify_Traffic(self.tgs[1], self.tgs[0] , self.port, protocol=flow_type, opt=flow_value["opt"], route=flow_value["route"])
        
        self.after()

    def verifyFlowsCount(self, spsession, expected, loops=30, interval=10, ports=[]):
        # Verify Flows count is consistent with "expected"(expected number) in specified loops.
        # In every loop, print the current flows
        # Below variables should be defined in test case
        # self.other_app: 'no' - current appliance, 'yes' - another appliance
        # return self.flows: get flows that satisfy with the expected count
        for i in range(loops):
            self.flows = self.fCli.getFlows(spsession, ports)

            if expected == 0 and self.flows['Result'] == False:
                return True
            logging.info("---------Loop %s: %s." % (i + 1, self.flows["Flows"]))
            if len(self.flows["Flows"]) >= 1:
                return True
            time.sleep(interval)
        return False

    def send_Verify_Traffic(self, server_tg, client_tg, port, protocol='udp', opt={}, route={}):
        self.spsessions[0].execute("active-flows reset-all")
        self.step.genStep("Start %s traffic testing." % protocol)
        if protocol == "udp" or protocol == "tcp":
            sendTrafficsOnPortsByIperf(server_tg, client_tg, port, protocol=protocol)
        elif protocol == "ping":
            pinging(client_tg, server_tg)

        time.sleep(10)
        ports = port if protocol == 'tcp' or protocol == 'udp' else ['0']
        assert_true(self.verifyFlowsCount(self.spsessions[0], 1, ports=ports))

        if len(opt) > 0:
            self.step.genStep("Get flow details - Optimization section.")

            details = None
            is_ok = True
            for i in range(10):
                is_ok = True
                flow_details = self.getFlowDetailRestByIPOthers(col=17, val=ports[0], ips=self.ips, other_app="no")
                if "Optimization" in list(flow_details['General'].keys()):
                    details = flow_details['General']['Optimization']
                if "Optimization" in list(flow_details.keys()):
                    details = flow_details['Optimization']['Optimization']
                self.step.genStep("Verify option values are correct.")
                for opt_key, opt_value in opt.items():
                    if details[opt_key] == opt_value:
                        continue
                    else:
                        is_ok = False
                        self.step.genInfo("Key: %s, Expect value: %s, Actual value: %s" % (opt_key, opt_value, details[opt_key]))
                        break
                if is_ok:
                    break
                else:
                    time.sleep(10)
            for opt_key, opt_value in opt.items():
                self.step.genInfo("Key:%s, Expected value:%s, Actual value:%s" %
                                  (opt_key, opt_value, details[opt_key]))
                assert_true(details[opt_key] == opt_value)

        if len(route) > 0:
            self.step.genStep("Get flow details - Route section.")
            details = self.getFlowDetailRestByIPOthers(col=17, val=ports[0], ips=self.ips, other_app="no")['General']['Route']

            self.step.genStep("Verify route option values are correct.")
            for route_key, route_value in route.items():
                if "Priority in Map" == route_key:
                    if "Priority in Map" in list(details.keys()):
                        self.step.genInfo("Key:%s, Expected route value:%s, Actual route value:%s" %
                                          (route_key, route_value, details[route_key]))
                        assert_true(route_value in details[route_key])
                    if "Priority in Map (ACL)" in list(details.keys()):
                        self.step.genInfo("Key:%s, Expected route value:%s, Actual route value:%s" %
                                          (route_key, route_value, details["Priority in Map (ACL)"]))
                        assert_true(route_value in details["Priority in Map (ACL)"])
                else:
                    self.step.genInfo("Key:%s, Expected route value:%s, Actual route value:%s" %
                                      (route_key, route_value, details[route_key]))
                    assert_true(route_value in details[route_key])

        self.step.genStep("Stop traffic.")

        if protocol == "udp" or protocol == "tcp":
            abortSendTrafficsByIperf(server_tg, client_tg)
        elif protocol == "ping":
            pingAbort(client_tg)

        self.spsessions[0].execute("active-flows reset-all")

    def restoreLabels(self):
        for num, sess in enumerate(self.spsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "label" in x]
            list(map(lambda x: sess.execute(x), cmds))
            sess.execute('write memory')

    def getTunnelByOverlay(self, spsession, overlay):
        ret = spsession.execute("show tunnel %s" % overlay)
        name = re.findall("%s\((.*\))" % overlay, ret)[0].split(")")[0]
        return name

    def add_sub_interface(self,spa, iface, ip, vlan=None, mask=None, wanNexthop=None, update_dep={}, label_id=None):
        '''
        :param spa:
        :param iface: interface name as a string eg. "lan0"
        :param ip:
        :param vlan: string value
        :param mask: integer value
        :param update_dep:{
        zone:
        label:
        fwmode:
        }
        :return:

        Enhancement : Added to pass mask as value in argument
        Enhancement Author: Anil Rao (19th April 2021)
        '''
        self.step.genStep("Add sub interface")
        dep_data = applianceGetBySp(RestURL.DEPLOYMENT, spa)
        for dep_ifaces in dep_data["modeIfs"]:  # dep_data["modeIfs"] is a list of dict, lan0/lan1/wan0
            if iface == dep_ifaces["ifName"]:
                dep_ifaces["applianceIPs"].append(dep_ifaces["applianceIPs"][0].copy())
                logging.info("ip.............%s......%s"%(ip,dep_ifaces["applianceIPs"][-1]["ip"]))
                dep_ifaces["applianceIPs"][-1]["ip"] = ip
                if vlan:
                    dep_ifaces["applianceIPs"][-1]["vlan"] = vlan
                if mask is not None:
                    dep_ifaces["applianceIPs"][-1]["mask"] = mask
                if wanNexthop is not None:
                    dep_ifaces["applianceIPs"][-1]["wanNexthop"] = wanNexthop
                if label_id is not None:
                    dep_ifaces["applianceIPs"][-1]["label"] = label_id
                logging.info("Deployment data to post %s"%dep_data)
                appliancePostBySp(RestURL.DEPLOYMENT,dep_data, spa)
                logging.info("Added sub iface %s with ip %s" % (iface,ip))
                if update_dep:
                    update_dep['phy_interface'] = iface
                    self.update_deployment_profile(spa, sub_int_update=True,sub_interfaces=[update_dep])
                    logging.info("Updated Deploymentfor sub iface %s with ip %s" % (iface, ip))
                break
        else:
            logging.warning("Unable to find the interface %s"%iface)


    def del_sub_interface(self,spa,iface,ip,vlan=None):
        '''
        :param spa:
        :param iface:
        :param ip:
        :param vlan:
        :return:
        '''
        self.step.genInfo("Delete sub interface")
        if vlan:
            vlan = int(vlan)
        dep_data = applianceGetBySp(RestURL.DEPLOYMENT, spa)
        flag = False
        for dep_ifaces in dep_data["modeIfs"]:  # dep_data["modeIfs"] is a list of dict, lan0/lan1/wan0
            if iface == dep_ifaces["ifName"]:
                for sub_iface in dep_ifaces["applianceIPs"]:
                    if sub_iface['ip'] == ip and sub_iface.get("vlan") == vlan:
                        dep_ifaces["applianceIPs"].pop(dep_ifaces["applianceIPs"].index(sub_iface))
                        logging.info("Going to delete the iface %s subinterface %s ip and vlan %s" % (iface,ip, str(vlan)))
                        logging.info("Deployment data to post %s" % dep_data)
                        appliancePostBySp(RestURL.DEPLOYMENT, dep_data, spa)
                        flag = True
                        break
                else:
                    logging.warning("Unable to find the sub interface ip :%s and vlan %s" % (ip,str(vlan)))
        return flag

    def configureVlanOnWanem(self, wanem_sess, vlan_id, wanem_vlan_int, wanem_vlan_ip):
        self.step.genStep("Configure vlan 100 for %s interface on wanem" % wanem_vlan_int)
        wanem_sess.execute('sudo modprobe 8021q')
        wanem_sess.execute('lsmod | grep 8021q')
        wanem_sess.execute('sudo vconfig add %s %s' % (wanem_vlan_int, vlan_id))
        wanem_sess.execute('ifconfig %s.%s %s/24 up' % (wanem_vlan_int, vlan_id, wanem_vlan_ip))
        #for ip in sp_vlan_ip:
        #    self.step.genStep("Add static route on Wanem")
        #    wanem_sess.execute('route add %s gw %s %s.%s' % (ip, wanem_vlan_ip, wanem_vlan_int, vlan_id))
        # tg.execute('ip route add <redacted-ip> via <redacted-ip> dev eth1.100')


    def removeVlanOnWanem(self, wanem_sess, vlan_id, wanem_vlan_int):
        #self.step.genStep("Remove static route on Wanem")
        #wanem_sess.execute('route del %s gw %s %s.%s' % (sp_vlan_ip, wanem_vlan_ip, wanem_vlan_int, vlan_id))
        # tg.execute('ip route del <redacted-ip> via <redacted-ip> dev eth1.100')
        self.step.genStep("Remove vlan 100 for %s interface on TG" % wanem_vlan_int)
        wanem_sess.execute('sudo vconfig rem %s.%s' % (wanem_vlan_int, vlan_id))


    # Overload the 'tearDown_Case' method restore specified configuration related case
    def tearDown_Case(self):
        pass

    def tearDown(self):
        try:
            self.tearDown_Case()
            if len(self.tgs) > 0:
                abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
                pingAbort(self.tgs[0])
                clearAllTgInfos(self.tgs)
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            for spsession in self.spsessions:
                spsession.execute('no access-list %s 10' % self.acl_name)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
