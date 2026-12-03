from api.common.apmgm_dependency import *
import lab_credentials
import appliancehelper
import UpgradeAppliance
import ipaddress
import copy


class SystemVxoaUserAuthAAATemp(FlowsHelpers, object):
    """
    Steps of this template:
    author: lyang
    date: 2020-02-27
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]

        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        if self.tb_para['testbed_type']=='hardware':
            self.tgs = createSpecificTgInfos(["tga1", "tgb1"])
        else:
            self.tgs = createSpecificTgInfos(["tga", "tgb"])
        self.tga = self.tgs[0]['tgsess']  # Traffic Generator A
        self.tgb = self.tgs[1]['tgsess']  # Traffic Generator B
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.wanemsession = createWanemCliSession(0)
        self.wanemsession2 = createWanemCliSession(1)

        self.tga_mgmt_addr = self.tgs[0]["mgmt_addr"]
        self.tgb_mgmt_addr = self.tgs[1]["mgmt_addr"]
        self.wanem_mgmt_addr = self.wanemsession.session['mgmt_addr']
        self.wanem2_mgmt_addr = self.wanemsession2.session['mgmt_addr']
        self.spa_wan0 = self.tb_para['SP1_APPIP']
        self.spb_wan0 = self.tb_para['SP2_APPIP']
        self.spa_lan0 = self.tb_para['SP1_LAN0']
        self.spb_lan0 = self.tb_para['SP2_LAN0']
        self.tga_eth1 = self.tb_para["TG1_DPIP"]
        self.tgb_eth1 = self.tb_para["TG2_DPIP"]
        self.wanem1_eth1 = self.tb_para["WANEM_DPIP1"]
        self.wanem1_eth2 = self.tb_para["WANEM_DPIP2"]
        self.mg_subnet = "%s0.0" % re.findall(r'\d+\.\d+\.', self.wanem1_eth1)[0]

        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)

        if self.tb_para['testbed_type'] == 'hardware':
            self.a_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
            self.b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        else:
            self.a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
            self.b_ne = [x for x in appliances if x['hostName'].endswith('B')][0]['id']
        self.authentication_order = ['local']  # list, 'local' must be in list, others can be 'radius' or 'tacacs+'
        # Note that self.auth_server_types is for CLI only
        self.auth_server_types = ['radius', 'tacacs+']
        # Note that self.server_auth_types is for REST API only
        self.server_auth_types = ['radius', 'tacacs']
        self.authorization_info_deault_group = ['admin', 'monitor']
        self.default_group = self.authorization_info_deault_group[0]
        # ['remote-first', 'local-only', 'remote-only']
        self.authorization_map_order = ['remote-first', 'local-only', 'remote-only']
        self.map_order = self.authorization_map_order[0]
        self.spsession = self.spsessions[0]
        self.reboot_required = False
        self.skip_errors = True
        self.postAuthenticationByGmsRest =False

        self.radius_servers = [self.tga_mgmt_addr, self.tgb_mgmt_addr, self.wanem_mgmt_addr]
        self.tacacs_servers = [self.tga_mgmt_addr, self.tgb_mgmt_addr, self.wanem_mgmt_addr]

        # SP default login and password
        self.default_login = "admin"
        self.default_password = lab_credentials.get('lab_password')
        # SP RADIUS/TACACS+ server login and password
        self.login = lab_credentials.get('aaa_user')
        self.password = lab_credentials.get('lab_password')

        # server_configuration must be a dict, and the format must be: {'radius': [{},{},{}],'tacacs': [{},{},{}]}
        self.server_configuration = {
            "radius":
                [
                    {"host": self.tga_mgmt_addr, "auth_port": 1812, "key": lab_credentials.get('lab_password'), "timeout": 3,
                     "retransmit": 1},
                    {"host": self.tgb_mgmt_addr, "auth_port": 1812, "key": lab_credentials.get('lab_password'), "timeout": 3,
                     "retransmit": 1},
                    {"host": self.wanem_mgmt_addr, "auth_port": 1812, "key": lab_credentials.get('lab_password'), "timeout": 3,
                     "retransmit": 1}
                ],
            "tacacs":
                [
                    {"host": "%s" % self.tga_mgmt_addr, "auth_port": 49, "auth_type": 'pap', "key": lab_credentials.get('lab_password'),
                     "timeout": 3, "retransmit": 1},
                    {"host": self.tgb_mgmt_addr, "auth_port": 49, "auth_type": 'pap', "key": lab_credentials.get('lab_password'),
                     "timeout": 3, "retransmit": 1},
                    {"host": self.wanem_mgmt_addr, "auth_port": 49, "auth_type": 'pap', "key": lab_credentials.get('lab_password'),
                     "timeout": 3, "retransmit": 1}
                ]
        }

        self.auth_method = {
            "1": {
                "self": 1,
                "name": "local"
            }
        }
        # Save configuration before every changes
        self.step.genStep("Get default authentication data on SPA and save it")
        authentication_json_data = self.getAuthenticationByRest()
        self.original_authentication = copy.deepcopy(authentication_json_data)
        if "default-group" in self.original_authentication.get('aaa').get('author'):
            self.author = {
                "default-group": "%s" % self.default_group,
                "map-order": "%s" % self.map_order
            }
        elif "default-user" in self.original_authentication.get('aaa').get('author'):
            self.author = {
                "default-user": "%s" % self.default_group,
                "map-order": "%s" % self.map_order
            }
        self.step.genStep("Start radius/tacacs+ server")
        self.tga.execute("systemctl restart radiusd")
        self.tgb.execute("systemctl restart radiusd")
        self.wanemsession.execute("systemctl restart radiusd")
        self.wanemsession2.execute("systemctl restart radiusd")
        self.tga.execute("service tac_plus restart")
        self.tgb.execute("service tac_plus restart")
        self.wanemsession.execute("service tac_plus restart")
        # Run tacacs server on wanem2 server with non-default port of 4949
        self.wanemsession2.execute("tac_plus -C /etc/tac_plus.conf -p 4949")
        self.init()

    # Overload the 'init' method to initialize variable
    def init(self):
        pass

    def sshLogin(self, src_tg, dest_sp, username, password, timeout=20):
        etx = '\x03'  # <Ctrl+C>
        self.step.genInfo('sshpass -p %s ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no %s@%s'
                          % (password, username, dest_sp))
        src_tg.execute('sshpass -p %s ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no %s@%s'
                             % (password, username, dest_sp), timeout=timeout)
        time.sleep(5)
        ret = src_tg.execute('en')
        self.step.genInfo("CLI: %s" % ret)
        if '#' in ret:
            self.step.genInfo("Logged in, return True")
            res = src_tg.execute('exit', timeout=10)
            return True

        res = src_tg.execute(etx, timeout=10)  # <Ctrl+C> to make sure quit password prompt
        time.sleep(1)
        self.step.genInfo(res)
        return False

    def systemVxoaUserAuthAAATemp(self):
        """
        Steps:
        :return: no return value
        """
        self.setEmptyAAAServers(server_auth_types=['radius', 'tacacs'])
        self.authentication_json_data = self.getAuthenticationByRest()
        self.before()

    def setEmptyAAAServers(self, server_auth_types):
        self.step.genInfo("Set empty for radius and tacas+ server")
        json_data = self.original_authentication
        for i in range(len(server_auth_types)):
            json_data["%s" % server_auth_types[i]] = {}
        ret = appliancePost(RestURL.AUTHENTICATION, json_data)
        self.step.genInfo(ret)

    def addMGMTRouteOnAppliance(self, spsession=""):
        self.step.genStep("Add management route for wan0.")
        if spsession == "" or spsession == self.spsessions[0]:
            self.spsessions[0].execute((" ip route %s /16 %s wan0 49 0.0.0.0") % (self.mg_subnet, self.wanem1_eth1))
        elif spsession == self.spsessions[1]:
            self.spsessions[1].execute((" ip route %s /16 %s wan0 49 0.0.0.0") % (self.mg_subnet, self.wanem1_eth2))
        # ip route <redacted-ip> /16 <redacted-ip> wan0 49 0.0.0.0  (Let package(<redacted-ip>) send to wanem1 to tgb)

    def removeMGMTRouteOnAppliance(self):
        self.step.genStep("Remove management route on appliance.")
        data = {"mgmt": []}
        appliancePostBySp(RestURL.NETWORK_ROUTES, data, self.sps[0])
        appliancePostBySp(RestURL.NETWORK_ROUTES, data, self.sps[1])

    def enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 20 seconds.")
        time.sleep(20)

    def overlaysSetupAndApply(self):
        deleteTunnel(self.spsessions)
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' in GMS Business Intent Overlays page." % ol)
        data = {"name": ol, "match": {"interfaceLabel": self.lan_labels[self.drive_data['lan_labels'][0]]},
                "useBackupOnBrownout": False,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [self.wan_labels[self.drive_data['wan_labels'][1]]]}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Wait for 30 secs.")
        time.sleep(30)

        self.step.genStep("Apply this overlay to both appliances, wait for a few seconds for overlay settings ready.")
        self.verifyTunnelsUpCount(self.spsessions, 3, loops=60, interval=15, passthroughinclude=False)

    def clearFlows(self):
        for i, sess in enumerate(self.spsessions):
            sess.execute('active-flows reset-all')
        time.sleep(5)

    def verifyFlowDetails(self, src_ip, dst_ip, exp_tx_action, port, app, sp):
        details = self.getFlowDetailRestByPortAndApp(src_ip=src_ip, dst_ip=dst_ip, port=port, app=app, sp=sp)
        self.step.genInfo(details)
        actual_tx_action = details['General']['Route']['Tx Action']

        self.step.genInfo(
            "Verify flow details-TX Action: Actual: %s, Expected: %s." % (actual_tx_action, exp_tx_action))
        assert_true(exp_tx_action in actual_tx_action)

    def getFlowDetailRestByPortAndApp(self, src_ip, dst_ip, port, app, sp):
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s, app: %s)." % (src_ip, dst_ip, port, app))
        if port == 1812:
            flows = applianceGetBySp('flows?filter=all&uptime=', sp)['flows']
        else:
            flows = applianceGetBySp('flows?filter=all', sp)['flows']
        flow = [x for x in flows if str(port) in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted(
            [x[9], x[16]]) and str(app) in x[3] and 'Deleted' not in x[28]][0]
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

    def configureSubInterfaceVLANId(self, json_data, interface_name="lan0", vlan_ip="", vlan_id=20, next_hop=""):
        subInterface_data = {
            "ip": vlan_ip,
            "mask": "24",
            "vlan": str(vlan_id),
            "subif": None,
            "wanNexthop": next_hop if interface_name.startswith("wan") else "",
            "wanSide": False if interface_name.startswith("lan") else True,
            "lanSide": False if interface_name.startswith("wan") else True,
            "dhcp": False,
            "harden": 0,
            "behindNAT": "none",
            "label": "",
            "maxBW": {'outbound': 4000} if interface_name.startswith("wan") else {}
        }
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                mIf["applianceIPs"].append(subInterface_data)
                break
        validate = appliancePost(RestURL.DEPLOYMENT_VALIDATE, json_data)
        self.step.genInfo("Valadate result: %s" % validate)
        assert_true(validate['err'] is None)
        ret = appliancePost(RestURL.DEPLOYMENT, json_data)
        self.step.genInfo(ret)
        return ret

    def changeRadiusServerSecretKey(self, server_session, key=None):
        if key is None:
            key = lab_credentials.get('lab_password')
        res = server_session.execute("cat /etc/raddb/clients.conf | grep 'secret ='")
        self.step.genInfo(res)
        self.step.genStep("sed -i 's/secret =.*/secret = %s/g' /etc/raddb/clients.conf" % key)
        server_session.execute("sed -i 's/secret =.*/secret = %s/g' /etc/raddb/clients.conf" % key)
        response = server_session.execute("cat /etc/raddb/clients.conf | grep 'secret ='")
        self.step.genInfo(response)
        lines = response.splitlines()
        for item in lines:
            assert_true(key in item)

        time.sleep(1)
        server_session.execute("systemctl restart radiusd")

    def changeTacacsServerSecretKey(self, server_session, key=None):
        if key is None:
            key = lab_credentials.get('lab_password')
        self.step.genStep("sed -i 's/key =.*/key = \"%s\"/g' /etc/tac_plus.conf" % key)
        server_session.execute("sed -i 's/key =.*/key = \"%s\"/g' /etc/tac_plus.conf" % key)
        response = server_session.execute("cat /etc/tac_plus.conf | grep 'key ='")
        assert_true(key in response)
        time.sleep(1)
        server_session.execute("service tac_plus restart")
        time.sleep(3)

    def configureAndVerifyServers(self):
        self.step.genStep("Post authentication server via REST")
        self.postAuthenticationByRest()
        self.step.genStep("Verify that the configured %s servers are correct" % self.server_auth_types)
        self.verifyAuthenticationServersConfiguration(self.spsessions[0], self.server_auth_types,
                                                      self.server_configuration)
        if self.reboot_required:
            self.rebootAppliance(sp_num=0)
        self.step.genStep("Verify that the configured servers are maintained across reboots")
        self.verifyAuthenticationServersConfiguration(self.spsessions[0], self.server_auth_types,
                                                      self.server_configuration)

    def configurAndVerifyAuthenticationOrders(self, authentication_order=None):
        """
        :param authentication_order: list
        :return:
        """
        if authentication_order is None:
            authentication_order = ['local']
        self.configAuthenticationOrderByCli(spsession=self.spsessions[0],
                                            authentication_order_list=authentication_order)
        self.step.genStep("Reboot appliance")
        if self.reboot_required:
            self.rebootAppliance(sp_num=0, login=self.login, password=self.password)

        self.step.genStep("Verify that auth order is maintained across reboots")
        self.verifyAuthenticationOrderByCLI(spsession=self.spsessions[0],
                                            authentication_order_list=authentication_order)
        self.step.genStep("Verify that the configured servers are maintained across reboots")
        self.verifyAuthenticationServersConfiguration(self.spsessions[0], self.server_auth_types,
                                                      self.server_configuration)

    def postAuthenticationByRest(self):
        response = self.__postAuthenticationByRest(authentication_json_data=self.authentication_json_data,
                                                   authentication_order=self.authentication_order,
                                                   default_group=self.default_group,
                                                   map_order=self.map_order)
        self.step.genInfo(response)

    def __postAuthenticationByRest(self, authentication_json_data, authentication_order, default_group, map_order):
        self.auth_method = {}
        for i, auth_method in enumerate(authentication_order):
            i = i + 1
            if auth_method:
                self.auth_method.update({"%s" % i: {"self": i, "name": "%s" % auth_method}})

        if "default-group" in self.original_authentication.get('aaa').get('author'):
            self.author = {
                "default-group": "%s" % default_group,
                "map-order": "%s" % map_order
            }
        elif "default-user" in self.original_authentication.get('aaa').get('author'):
            self.author = {
                "default-user": "%s" % default_group,
                "map-order": "%s" % map_order
            }
        aaa = {
            "auth_method": self.auth_method,
            "author": self.author
        }

        server_configuration_json_data = authentication_json_data
        server_configuration_json_data.update({"aaa": aaa})
        servers = self.setServersConfigurationByTypes(server_auth_types=self.server_auth_types,
                                                      server_configuration=self.server_configuration)
        for server in self.server_auth_types:
            if server in servers:
                if servers.get(server):
                    server_configuration_json_data.update({"%s" % server: servers.get(server)})
        # Convert dict to json format
        data = json.dumps(server_configuration_json_data)
        data = json.loads(data)
        self.step.genInfo(data)
        if self.postAuthenticationByGmsRest:
            response = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_AUTHENTICATION % self.a_ne, data)
        else:
            response = appliancePost(RestURL.AUTHENTICATION, data)
        return response

    def setServersConfigurationByTypes(self, server_auth_types, server_configuration):
        self.step.genInfo("Add multiple types of servers")
        auth_server_type_json_data = {}
        for server_auth_type in server_auth_types:
            servers = server_configuration.get(server_auth_type)
            server_json = {}
            for i, server in enumerate(servers):
                i = i + 1
                if "self" in server:
                    servers_json_data = {"self": "%s" % server.get('self')}
                else:
                    servers_json_data = {"self": "%d" % i}
                servers_json_data.update({"enable": True})
                if server.get('host'):
                    servers_json_data.update({"address": server.get('host')})
                if server.get('auth_port'):
                    servers_json_data.update({"auth-port": server.get('auth_port')})
                if server.get('key'):
                    servers_json_data.update({"key": server.get('key')})
                if server.get('auth_type'):
                    servers_json_data.update({"auth-type": server.get('auth_type')})
                if server.get('timeout'):
                    servers_json_data.update({"timeout": server.get('timeout')})
                if server.get('retransmit'):
                    servers_json_data.update({"retransmit": server.get('retransmit')})

                server_json.update({"%d" % i: servers_json_data})
            if server_json:
                auth_server_type_json_data.update({"%s" % server_auth_type: {"server": server_json}})
            else:
                auth_server_type_json_data.update({"%s" % server_auth_type: {}})
        return auth_server_type_json_data

    def getAuthenticationByRest(self):
        self.step.genInfo("Get Authentication By Rest")
        rest_data = applianceGet(RestURL.AUTHENTICATION)
        return rest_data

    def configureAuthenticationByRest(self, json_data, other_app='no'):
        self.step.genStep("Configure Appliance Authentication with Rest API")
        ret = appliancePost(RestURL.AUTHENTICATION, json_data, other_app)
        self.step.genInfo(ret)

    def configAuthenticationOrderByCli(self, spsession, authentication_order_list=['local']):
        """
        :param spsession: object self.spsessions[0]
        :param authentication_order_list: list
        :return:
        """
        assert_true('local' in authentication_order_list)
        self.step.genStep("Configure authentication order via CLI")
        authentication_order = " ".join(authentication_order_list)
        cmd = "aaa authentication login default %s" % authentication_order
        spsession.execute(cmd)
        spsession.execute("wr m")
        self.verifyAuthenticationOrderByCLI(spsession, authentication_order_list)

    def verifyAuthenticationOrderByCLI(self, spsession, authentication_order_list):
        authentication_order = " ".join(authentication_order_list)
        cmd = "aaa authentication login default %s" % authentication_order
        output = spsession.execute("show running-config")
        assert_true(cmd in output)

    def verifyAuthorizationMapOrderByCLI(self, spsession, map_order):
        if map_order != "remote-first":
            cmd = "aaa authorization map order %s" % map_order
            output = spsession.execute("show running-config")
            assert_true(cmd in output)

    def verifyAuthorizationDefaultGroup(self, spsession, default_group):
        if default_group == "monitor":
            cmd = "aaa authorization default-group %s" % default_group
            output = spsession.execute("show running-config")
            assert_true(cmd in output)

    def verifyAuthorizationMapOrderByRest(self, map_order):
        authentication = self.getAuthenticationByRest()
        assert_true(map_order == authentication.get('aaa').get('author').get('map-order'))

    def verifyAuthorizationDefaultGroupByRest(self, default_group):
        authentication = self.getAuthenticationByRest()
        if "default-group" in self.original_authentication.get('aaa').get('author'):
            assert_true(default_group == authentication.get('aaa').get('author').get('default-group'))
        elif "default-user" in self.original_authentication.get('aaa').get('author'):
            assert_true(default_group == authentication.get('aaa').get('author').get('default-user'))

    def verifySSHLoginWithDifferentServers(self):
        self.postAuthenticationByRest()

        self.step.genStep("From TGA perform ssh to LAN0 of the SPA appliance with correct username:%s,password:%s"
                          % (self.login, self.password))
        result = self.sshLogin(src_tg=self.tga, dest_sp=self.spa_lan0,
                               username=self.login, password=self.password)
        self.step.genInfo("Expect result is True, actual it is %s" % result)
        assert_true(result)

        self.step.genStep("From TGA perform ssh to LAN0 of the SPA appliance with incorrect username:%s,password:%s"
                          % (self.login, self.password))
        result = self.sshLogin(src_tg=self.tga, dest_sp=self.spa_lan0,
                               username=self.login, password="incorrect")
        self.step.genInfo("Expect result is False, actual it is %s" % result)
        assert_false(result)

    def verifySSHLoginWithCorrectLoginAccount(self):
        self.step.genStep("From TGA perform ssh to LAN0 of the SPA appliance with correct username:%s,password:%s"
                          % (self.login, self.password))
        result = self.sshLogin(src_tg=self.tga, dest_sp=self.spa_lan0,
                               username=self.login, password=self.password)
        # If fail, try one more time after 30 seconds
        if not result:
            logging.info("Waiting for 30 seconds, then will try login one more time")
            time.sleep(30)
            result = self.sshLogin(src_tg=self.tga, dest_sp=self.spa_lan0,
                      username=self.login, password=self.password)
        self.restoreDefaultSshLogin()
        self.step.genInfo("Expect result is True, actual it is %s" % result)
        assert_true(result)

    def addAuthenticationServers(self, spsession, auth_server_types, server_configuration):
        """
        Add multiple types of servers
        :param spsession: object self.spsessions[0]
        :param auth_server_types: list ['radius', 'tacacs+']
        :param server_configuration: dict {'radius': [{},{},{}],'tacacs+': [{},{},{}]}
        :return:
        """
        self.step.genInfo("Add multiple types of servers")
        for auth_server_type in auth_server_types:
            servers = server_configuration.get(auth_server_type)

            for server in servers:
                host = server.get('host')
                auth_port = server.get('auth_port')
                key = server.get('key')
                timeout = server.get('timeout')
                retransmit = server.get('retransmit')
                self.addAaaConfigurationServerByCli(auth_server_type=auth_server_type, spsession=spsession, host=host,
                                                    auth_port=auth_port, key=key, timeout=timeout,
                                                    retransmit=retransmit)

    def verifyAuthenticationServersConfiguration(self, spsession, auth_server_types, server_configuration):
        """
        Verify that authentication servers are configured
        :param spsession: object self.spsessions[0]
        :param auth_server_types: list ['radius', 'tacacs+']
        :param server_configuration: dict {'radius': [{},{},{}],'tacacs+': [{},{},{}]}
        :return:
        """
        for auth_server_type in auth_server_types:
            servers = server_configuration.get(auth_server_type)
            for server in servers:
                host = server.get('host')
                self.step.genInfo("Check running-config")
                if auth_server_type == "radius":
                    cmd_config = "radius-server host %s" % host
                    self.step.genInfo(cmd_config)
                elif auth_server_type == "tacacs+":
                    cmd_config = "tacacs-server host %s" % host
                elif auth_server_type == "tacacs":
                    cmd_config = "tacacs-server host %s" % host
                output = spsession.execute("show running-config")
                assert_true(cmd_config in output)

    def deleteAuthenticationServers(self, spsession, auth_server_types, server_configuration):
        """
        Delete multiple types of servers
        :param spsession:
        :param auth_server_types:
        :param server_configuration:
        :return:
        """
        self.step.genInfo("Add multiple types of servers")
        for auth_server_type in auth_server_types:
            servers = server_configuration.get(auth_server_type)

            for server in servers:
                host = server.get('host')
                self.deleteAaaConfigurationServer(auth_server_type=auth_server_type, spsession=spsession, host=host)

    def addAaaConfigurationServerByCli(self, auth_server_type, spsession, host, auth_port, key, auth_type="pap",
                                       timeout=3, retransmit=1):
        """
        Add aaa configuration servers
        :param auth_server_type: string radius, tacacs+
        :param spsession: object self.spsessions[0]
        :param host: string <redacted-ip>
        :param auth_port: string or int
        :param key: string
        :param auth_type: string pap, ascii; default pap
        :param timeout: int default 3
        :param retransmit: int default 1
        :return:
        """
        if auth_server_type == "radius":
            cmd = "radius-server host %s auth-port %s key %s timeout %s retransmit %s" % (
                host, auth_port, key, timeout, retransmit)
        elif auth_server_type == "tacacs+":
            cmd = "tacacs-server host %s auth-port %s auth-type %s key %s timeout %s retransmit %s" % (
                host, auth_port, auth_type, key, timeout, retransmit)
        spsession.execute(cmd)
        spsession.execute("wr m")
        time.sleep(1)
        self.step.genInfo("Check running-config")
        if auth_server_type == "radius":
            cmd_config = "radius-server host %s" % host
            self.step.genInfo(cmd_config)
        elif auth_server_type == "tacacs+":
            cmd_config = "tacacs-server host %s" % host
        output = spsession.execute("show running-config")
        assert_true(cmd_config in output)

    def deleteAaaConfigurationServer(self, auth_server_type, spsession, host):
        """
        Delete aaa configuration servers
        :param auth_server_type: string radius, tacacs+
        :param spsession: object self.spsessions[0]
        :param host: string <redacted-ip>
        :return:
        """
        if auth_server_type == "radius":
            spsession.execute("no radius-server host %s" % host)
        elif auth_server_type == "tacacs+":
            spsession.execute("no tacacs-server host %s" % host)
        spsession.execute("wr m")
        time.sleep(1)

    def verifyServersCounts(self, server, count):
        self.step.genInfo("Verify Radius Server count")
        time.sleep(3)
        response = applianceGet(RestURL.AUTHENTICATION)
        self.step.genInfo(response)
        servers = response.get[server].get['server']
        self.step.genInfo("%s: %s" % (len(servers), servers))
        if len(servers) == count:
            return True
        return False

    def rebootAppliance(self, sp_num, login=None, password=None):
        """
        :param sp_num: 0
        :param login: default value lab_credentials 'lab_password'
        :param password: default value lab_credentials 'lab_password'
        :return:
        """
        if login is None:
            login = lab_credentials.get('lab_password')
        if password is None:
            password = lab_credentials.get('lab_password')
        rebootApp(spsession=self.spsessions[sp_num])
        self.reconnectSpsession(sp_num=0, login=login, password=password)

    def restoreDefaultSshLogin(self, sp_num=0):
        self.step.genInfo("Restore authentication login default to local")
        self.spsessions[sp_num].execute("aaa authentication login default local")
        self.spsessions[sp_num].execute("wr m")
        self.spsessions[sp_num].close()
        self.reconnectSpsession(sp_num=sp_num, login=self.default_login, password=self.default_password)
        time.sleep(3)

    def reconnectSpsession(self, sp_num, login=None, password=None):
        if login is None:
            login = lab_credentials.get('lab_password')
        if password is None:
            password = lab_credentials.get('lab_password')
        self.spsessions[sp_num].close()
        self.sps[sp_num]["login"] = login
        self.sps[sp_num]["password"] = password
        self.spsessions[sp_num] = ApplianceSession(self.sps[sp_num])

    def restoreAuthenticationByRest(self):
        self.step.genStep("Restore authentication order to original.")
        self.restoreDefaultSshLogin()
        response = appliancePost(RestURL.AUTHENTICATION, self.original_authentication)
        self.step.genInfo(response)

    def restoreInterfaces(self, spsessions, sps):
        """
        Restore interfaces on both appliances with init config
        spsessions: sessions for both appliances
        sp: nodes info for both appliances
        """
        for i, spsession in enumerate(spsessions):
            cmds = [x for x in sps[i]['init_script'].split('\r\n') if 'system router' in x]
            list(map(lambda x: spsession.execute('no system router rtr%s' % x), list(range(1, 5))))
            list(map(lambda x: spsession.execute(x), cmds))
            spsession.execute('write memory')
        time.sleep(60)

    def createLoopbackInterface(self, sp, loopback_interface, loopback_ip, nmask=32, zone=0):
        """
        Create the loopback interface
        :param sp: sp   ;e.g: self.sps[0]
        :param nmask: mask   ;e.g: 24
        :param local_ip: ip for loopback
        :param loopback_interface: loopback interface   ;e.g: lo1
        :param zone: zone id
        :return:
        """
        json_data = {loopback_interface: {"nmask": nmask, "zone": zone, "admin": True, "label": "", "ipaddr": loopback_ip}}
        appliancePostBySp(RestURL.LOOPBACK, json_data, sp)

    def deleteLoopbackInterface(self, sp, loopback_interface):
        """
        Delete the loopback interface
        :param sp: sp   ;e.g: self.sps[0]
        :param loopback_interface: loopback interface   ;e.g: lo1
        :return:
        """
        loopback_data = applianceGetBySp(RestURL.LOOPBACK, sp)
        loopback_data.pop(loopback_interface, None)
        appliancePostBySp(RestURL.LOOPBACK, loopback_data, sp)

    def changeAAASrcInterface(self, sp, interface='any'):
        """
        Change the source interface for aaa (RADIUS/TACACS+)
        :param sp: sp   ;e.g: self.sps[0]
        :param interface: interface   ;e.g: any, lo1, lan0, wan0
        :return:
        """
        json_data = {"aaa": {"self": "aaa", "displayname": "RADIUS/TACACS+", "srcinf": interface}}
        appliancePostBySp(RestURL.MANAGEMENT_SERVICES, json_data, sp)

    def before(self):
        pass

    def after(self):
        pass

    def tear_down(self):
        pass

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.restoreAuthenticationByRest()
            self.tear_down()
            self.step.genStep("Close sessions.")
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
            closeWanemCliSession(self.wanemsession)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

