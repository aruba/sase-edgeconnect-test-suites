from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import base64
import lab_credentials

class SystemVxoaAvcSaasTemp(FlowsHelpers, unittest.TestCase):
    """
    Steps of this template:
    1.Create a tunnel between the local and remote appliances
    2.Verify the tunnels are up
    3.Enable SaaS Optimization
    4.Using Rest API to option Office365 in optimization table
    5.Add a policy rule on both appliances, (eg:ACL policy set "IP Intelligence" with Office365)
    6.Set the route policy destination on local appliance and remote appliance
    7.Send openssl command to the internet
    8.Check the flow details
    9.Check /var/log/messages on appliance, verify there aren't any sysd errors.

    Testbed:SqaSaaSAws
    author: xkong
    """
    #Overload the 'init' method to initialize or change variable
    def init(self):
        pass

    #Overload the 'after' method for some special cases
    def after(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.tgs_info = createSpecificTgInfos()
        self.tga = self.tgs_info[0] # Traffic Generator A
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tunnelName = []
        #Add ACL name
        self.acl_name = genRandomChar("alphabet", 8)
        self.spa_ip = self.tb_para['SP1_APPIP']
        self.spb_ip = self.tb_para['SP2_APPIP']
        self.spa_nat = self.tb_para['SP1_NAT']
        self.spb_nat = self.tb_para['SP2_NAT']
        self.tga_eth1_ip = self.tb_para['TG1_DPIP']
        self.tunnelName = ["%s_to_ecvb" % self.sps[0]['name'],
                           "%s_to_ecva" % self.sps[1]['name']]
        self.gms_host = GmsTestGlobals.getGMSHost()
        self.gms_ip = self.gms_host['mgmt_addr']
        # Get TGb eth1 IP/Subnet
        self.tga_src_ip= self.__generateTgIp(self.tga_eth1_ip)
        # Default traffic type:destination_tunnel
        self.traffic_to_type = self.drive_data['traffic_to_type'][0]
        # QOS
        self.traffic_class_number = '1'
        self.lan_dscp_configured = self.drive_data['lan_dscp_configured'][0]
        self.wan_dscp_configured = self.drive_data['lan_dscp_configured'][0]
        # Opt
        self.header_compression = 'No'
        self.payload_compression = 'No'
        self.tcp_accel = 'Yes'
        self.network_memory = 'Balanced'
        self.cifs_accele = "No"
        self.cifs_accele_configured = "No"
        self.tcp_accel_configured = 'No'
        self.saas_application_name = self.drive_data['saas_application_name'][0]
        self.saas_App_name_list = [self.saas_application_name]
        # Server:login.microsoftonline.com:443
        self.server_name = self.drive_data['server'][0]
        self.port =  self.drive_data['port'][0]
        self.flowsDetail = {}
        self.beyond9112 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0405')))
        self.init()

    def systemVxoaAvcDomainTemp(self):
        self.__setUpOptimizingSaaSServices()
        #self.__enableLocalSubnets()
        self.configNATInbound()
        if not self.verifyTunnelUp(self.tunnelName[0], loops=5):
            self.createIPSecTunnels()
            #assert_true(self.__verifyTunnelStatus())
            assert_true(self.verifyTunnelUp(self.tunnelName[0], loops=5))

        self.configACLPolicy()
        self.configQosPolicy()
        self.configRoutePolicy()
        self.configOptPolicy()

        self.verifyFlowsDetails()
        self.verifyFlowTable()
        self.after()
        self.__verifyLogNoErr()

    #Create IPSec Tunnel between SP1 and SP2
    def createIPSecTunnels(self):
        if compareApplianceVersion(self.spsessions[0],'8.2.0'):
            deleteTunnel(self.spsessions)
            if self.beyond9112 or getApplianceVersion(self.spsessions[0], 'first_4d_int') == 9060:
                # Added IKE identifier beyond <redacted-ip> and <redacted-ip> - VXOA-61247
                data_vxa={"sqasaas-ecva_to_ecvb":{"alias":"sqasaas-ecva_to_ecvb","mode":"ipsec","source":self.drive_data['sqasaas-ecva_to_ecvb_ip'][0],"destination":self.drive_data['sqasaas-ecva_to_ecvb_ip'][1],"admin":"up","pkt":{"fec_enable_str":"disable","reorder_wait":100,"fec_reset_intvl":10,"fec_max_ratio":10,"fec_min_ratio":0},"threshold":{"retry_count":30,"fastfail":0,"latency":0,"loss":0,"jitter":0,"fastfail-wait-base":150,"fastfail-wait-rtt":2},"ctrl_pkt":{"dscp":"be"},"auto_mtu":True,"max_bw_auto":True,"min_bw":100,"udp_dest_port":4163,"udp_flows":256,"ipsec_enable":True,"ipsec":{"security":{"ah":{"algorithm":"sha1"},"esp":{"algorithm":""}},"lifetime":360,"lifebytes":0,"pfs":True,"pfsgroup":"14","ike_aalg":"sha1","ike_ealg":"default","dhgroup":"14","ike_lifetime":360,"dpd_delay":300,"dpd_retry":5,"id_type":"address","id_str":"","exchange_mode":"main","ike_version":1,"ike_id_local":self.drive_data['sqasaas-ecvb_to_ecva_ip'][1],"ike_id_remote":""},"ipsec_arc_window":"1024","presharedkey":lab_credentials.get('ipsec_psk')}}
                data_vxb={"sqasaas-ecvb_to_ecva":{"alias":"sqasaas-ecvb_to_ecva","mode":"ipsec","source":self.drive_data['sqasaas-ecvb_to_ecva_ip'][0],"destination":self.drive_data['sqasaas-ecvb_to_ecva_ip'][1],"admin":"up","pkt":{"fec_enable_str":"disable","reorder_wait":100,"fec_reset_intvl":10,"fec_max_ratio":10,"fec_min_ratio":0},"threshold":{"retry_count":30,"fastfail":0,"latency":0,"loss":0,"jitter":0,"fastfail-wait-base":150,"fastfail-wait-rtt":2},"ctrl_pkt":{"dscp":"be"},"auto_mtu":True,"max_bw_auto":True,"min_bw":100,"udp_dest_port":4163,"udp_flows":256,"ipsec_enable":True,"ipsec":{"security":{"ah":{"algorithm":"sha1"},"esp":{"algorithm":""}},"lifetime":360,"lifebytes":0,"pfs":True,"pfsgroup":"14","ike_aalg":"sha1","ike_ealg":"default","dhgroup":"14","ike_lifetime":360,"dpd_delay":300,"dpd_retry":5,"id_type":"address","id_str":"","exchange_mode":"main","ike_version":1,"ike_id_local":self.drive_data['sqasaas-ecva_to_ecvb_ip'][1],"ike_id_remote":""},"ipsec_arc_window":"1024","presharedkey":lab_credentials.get('ipsec_psk')}}
            else:
                data_vxa={"sqasaas-ecva_to_ecvb":{"alias":"sqasaas-ecva_to_ecvb","mode":"ipsec","source":self.drive_data['sqasaas-ecva_to_ecvb_ip'][0],"destination":self.drive_data['sqasaas-ecva_to_ecvb_ip'][1],"admin":"up","pkt":{"fec_enable_str":"disable","reorder_wait":100,"fec_reset_intvl":10,"fec_max_ratio":10,"fec_min_ratio":0},"threshold":{"retry_count":30,"fastfail":0,"latency":0,"loss":0,"jitter":0,"fastfail-wait-base":150,"fastfail-wait-rtt":2},"ctrl_pkt":{"dscp":"be"},"auto_mtu":True,"max_bw_auto":True,"min_bw":100,"udp_dest_port":4163,"udp_flows":256,"ipsec_enable":True,"ipsec":{"security":{"ah":{"algorithm":"sha1"},"esp":{"algorithm":""}},"lifetime":360,"lifebytes":0,"pfs":True,"pfsgroup":"14","ike_aalg":"sha1","ike_ealg":"default","dhgroup":"14","ike_lifetime":360,"dpd_delay":300,"dpd_retry":5,"id_type":"address","id_str":"","exchange_mode":"main","ike_version":1,"ike_id_local":"","ike_id_remote":""},"ipsec_arc_window":"1024","presharedkey":lab_credentials.get('ipsec_psk')}}
                data_vxb={"sqasaas-ecvb_to_ecva":{"alias":"sqasaas-ecvb_to_ecva","mode":"ipsec","source":self.drive_data['sqasaas-ecvb_to_ecva_ip'][0],"destination":self.drive_data['sqasaas-ecvb_to_ecva_ip'][1],"admin":"up","pkt":{"fec_enable_str":"disable","reorder_wait":100,"fec_reset_intvl":10,"fec_max_ratio":10,"fec_min_ratio":0},"threshold":{"retry_count":30,"fastfail":0,"latency":0,"loss":0,"jitter":0,"fastfail-wait-base":150,"fastfail-wait-rtt":2},"ctrl_pkt":{"dscp":"be"},"auto_mtu":True,"max_bw_auto":True,"min_bw":100,"udp_dest_port":4163,"udp_flows":256,"ipsec_enable":True,"ipsec":{"security":{"ah":{"algorithm":"sha1"},"esp":{"algorithm":""}},"lifetime":360,"lifebytes":0,"pfs":True,"pfsgroup":"14","ike_aalg":"sha1","ike_ealg":"default","dhgroup":"14","ike_lifetime":360,"dpd_delay":300,"dpd_retry":5,"id_type":"address","id_str":"","exchange_mode":"main","ike_version":1,"ike_id_local":"","ike_id_remote":""},"ipsec_arc_window":"1024","presharedkey":lab_credentials.get('ipsec_psk')}}
            appliancePost("addMultipleTunnels",data=data_vxa)
            appliancePost("addMultipleTunnels",data=data_vxb,other_app='yes')
        else:
            resetTunnel(self.spsessions, self.sps)

    def __verifyTunnelStatus(self):
        self.step.genStep('Verify that tunnel state changes to up')
        for sess in self.spsessions:
            for i in range(30):
                response = getTunnelInfo(sess)
                if response['Oper'] == 'Up - Active' or response['Oper'] == 'Up - Active - Idle':
                    return True
                self.step.genInfo('Wait for 5 seconds.')
                time.sleep(5)
            return False

    def configACLPolicy(self):
        pass

    def configQosPolicy(self):
        pass

    def configOptPolicy(self):
        pass

    def __setUpOptimizingSaaSServices(self):
        #Enable SaaS optimization enables the appliance to contact Ecorg's Unity Cloud Intelligence Service and download information about SaaS services.
        self.step.genStep('Using CLI command to enable SaaS optimization on both appliances.')
        for i,sess in enumerate(self.spsessions):
            sess.execute("saas enable")
            sess.execute("write memory")
        #time.sleep(6)

        for app in ['no','yes']:
            appName = 'A' if app == 'no' else 'B'
            self.step.genInfo('Cloud application config in appliance %s' % appName)
            for i in range(10):
                self.step.genStep('Loop [%s]----Get Cloud Application' % (i))
                allCloudRes = applianceGet(RestURL.CLOUD_APPLICATIONS_CONFIG,app)
                if allCloudRes != {} and 'application' in allCloudRes:
                    self.__optionSaaSApplicationName(allCloudRes, app, self.saas_App_name_list)
                    break
                else:
                    self.step.genInfo('Wait for 5 seconds')
                    time.sleep(5)

    def __optionSaaSApplicationName(self, allCloudRes, app, saasAppNames=[]):
        self.step.genStep('Using Rest API to option %s in optimization table' % saasAppNames)
        for appName in saasAppNames:
            countFlag = 0
            for appNum in allCloudRes['application']:
                if allCloudRes['application'][appNum]['app_name'] == appName:
                    json_data = {"num_pings": allCloudRes['num_pings'],
                                 "application": [{"domain": allCloudRes['application'][appNum]['domain'],
                                                  "self": allCloudRes['application'][appNum]['self'],
                                                  "ssl_enabled": allCloudRes['application'][appNum]['ssl_enabled'],
                                                  "enabled": True,
                                                  "app_name": appName,
                                                  "ports": "",
                                                  "client_enabled": True,
                                                  "rtt_threshold": allCloudRes['application'][appNum]['rtt_threshold'],
                                                  "user_modified": allCloudRes['application'][appNum]['user_modified']}],
                                 "rtt_interval": allCloudRes['rtt_interval'],
                                 "enable": True,
                                 "user_modifed": allCloudRes['user_modifed']
                                 }
                    res = appliancePost(RestURL.CLOUD_APPLICATIONS_CONFIG, json_data, app)
                    assert_equal(res, "Successfully applied SaaS Optimization changes")
                    self.step.genInfo('Successfully applied SaaS Optimization changes, SaaSAppName:%s' % appName)
                    countFlag = countFlag + 1
            if countFlag == 0:
                assert_true(False, "Couldn't find %s in the optimization table" % appName)

    def __disableSaaSServices(self):
        self.step.genStep('Using CLI command to disable SaaS optimization on both appliances.')
        for i,sess in enumerate(self.spsessions):
            sess.execute("saas disable")
            sess.execute("write memory")

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        #self.step.genInfo("Sleep 10 seconds.")
        #time.sleep(10)

    def configRoutePolicy(self):
        #Add route policy both appliance, so as that flow traffic can pass though tunnel.
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match acl %s' % self.acl_name)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        #time.sleep(3)

    def verifyFlowTable(self):
        # Generate SSL Traffic via openssl s_client on client tg
        # Get flows for specified columns, please see below col_name(col_num)
        # Application(3), IP1(9), Port1(10), IP2(16), Port2(17), Protocol(26), Outbound Tunnel(27),
        if self.traffic_to_type != 'destination_tunnel':
            self.step.genStep("Check the flow details on Appliance A")
            flow = self.__getFlows([3,9,16,17,27], other_app='no',ports=self.port)
            self.step.genInfo('Flow table: %s' % flow)
            actual_flow = flow[0][4]
            expect_flow = self.traffic_to_type
        else:
            self.step.genStep('Check the flow details on appliance B')
            flow = self.__getFlows([3,9,16,17,27], other_app='yes',ports=self.port)
            self.step.genInfo('Flow table: %s' % flow)
            actual_flow = flow[0][4]
            expect_flow = self.tunnelName[1]
        self.step.genInfo("Actual appliance: %s. Expected appliance: %s" % (actual_flow, expect_flow))
        expect_flow = 'pass-through' if expect_flow == 'pass-through-unshaped' else expect_flow
        assert_true(expect_flow in actual_flow)

    def __getFlows(self, columns=None, other_app='no',ports=[]):
        # Get flows for specified columns, please see below col_name(col_num)
        # Application(3), IP1(9), Port1(10), IP2(16), Port2(17), Protocol(26), Outbound Tunnel(27),
        if self.flowsDetail != {}:
            flows = self.flowsDetail
        else:
            flows = self.__filterFlow(other_app, ports)
        if isinstance(columns, list):
            flows = selColumns(flows, columns)
        for i in range(len(flows)):
            flows[i] = [str(x) for x in flows[i]]
        return flows

    def __filterFlow(self, other_app='no', ports=[]):
        # Get flows for specified columns, please see below col_name(col_num)
        # Application(3), IP1(9), Port1(10), IP2(16), Port2(17), Protocol(26), Outbound Tunnel(27),
        if len(ports) == 0:
            flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if x[27] not in ['Error', 'None', ''] and x[3] not in "https"]
        else:
            flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if (x[27] not in ['Error', 'None', '']) and ((str(x[10]) in ports or str(x[17]) in ports) and (str(x[9]) in self.tga_eth1_ip)  and (str(x[16]) not in [self.gms_ip, self.spa_ip, self.spb_ip]))]
        self.step.genInfo(flows)
        flows.sort(key = lambda x: x[1]) # Sort by flow ID
        flows = [flows[-1]] # Get the latest flow
        return flows

    def verifyFlowsDetailsPolicySection(self, priority='10',other_app='no', policy='Route'):
        if other_app != 'no':
            app='B'
        else:
            app='A'
        self.step.genStep('Verify Flow details[port: %s]: %s policy: map1 and priority:%s on Appliance %s' % (self.port, policy, priority, app))
        json_data = {}
        for i in range(12):
            self.step.genStep('Loop [%s]----Verify flow details.' % (i))
            self.sendOpensslCommand()
            json_data = self.getFlowDetails(other_app)
            if json_data != {}:
                if compareApplianceVersion(self.spsessions[0],(lab_credentials.get('ip_0369') + '_84107')) and policy=='Optimization':
                    json_data = json_data['Optimization'][policy]
                else:
                    json_data = json_data['General'][policy]
                self.step.genInfo(json_data)
                pri_key = "Priority in Map" if "Priority in Map" in json_data else "Priority in Map (ACL)"
                json_data[pri_key] = re.sub(r'\s.*\)', '', json_data[pri_key])
                self.step.genInfo('Actual map:%s ,priotity:%s'%(json_data['Map Name'],json_data[pri_key]))
                self.step.genInfo('Expected map:map1 ,priotity:%s' % priority)
                if json_data['Map Name'] == 'Built-in Policy' and json_data[pri_key] == priority:
                    if policy=='QoS':
                        self.__verifyQosInFlowDetails(json_data)
                    if policy == 'Optimization':
                        if self.__verifyOptInFlowDetails(json_data) == False:
                            self.abortOpensslFlows()
                            time.sleep(8)
                            continue
                    return True
            self.step.genInfo('Wait for 5 seconds.')
            time.sleep(5)
        return False

    def getFlowDetails(self, other_app):
        json_data = {}
        if self.port == '53':
            json_data = self.getFlowDetailRest(col=17, val=self.port, other_app=other_app)
        else:
            json_data = self.__getFlowDetailRest(other_app=other_app, ports=self.port)
        return json_data

    def __getFlowDetailRest(self, other_app='no', ports=[]):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        flows =  self.__filterFlow(other_app, ports)
        self.flowsDetail = flows
        details = {}
        self.step.genInfo(flows)
        for flow in flows:
            raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), other_app)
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

    def __verifyOptInFlowDetails(self, json_data):
        sp_version = getApplianceVersion(self.spsessions[0], "first_3d_int")
        self.step.genInfo('Get spa version: %s' % sp_version)

        if (json_data['TCP Acceleration Status'] == self.tcp_accel):
            self.step.genStep('Verify the domain traffic TCP Accel[%s] in the flow details' % self.tcp_accel)
            self.step.genInfo("Actual TCP Accel: %s. Expected TCP Accel: %s" % (json_data['TCP Acceleration Status'], self.tcp_accel))
            if sp_version > 814:
                self.step.genStep('Verify the domain traffic Header Compression[%s] in the flow details' % self.header_compression)
                self.step.genInfo("Actual Header Compression: %s. Expected Header Compression: %s" % (json_data['Header Compression'], self.header_compression))
                assert_equal(json_data['Header Compression'], self.header_compression)

            self.step.genStep('Verify the domain traffic Payload Compression[%s] in the flow details' % self.payload_compression)
            self.step.genInfo("Actual Payload Compression: %s. Expected Payload Compression: %s" % (json_data['Payload Compression'], self.payload_compression))
            assert_equal(json_data['Payload Compression'], self.payload_compression)

            self.step.genStep('Verify the domain traffic TCP Accel configured[%s] in the flow details' % self.tcp_accel_configured)
            self.step.genInfo("Actual TCP Accel configured: %s. Expected TCP Accel configured: %s" % (json_data['TCP Acceleration Configured'], self.tcp_accel_configured))
            assert_equal(json_data['TCP Acceleration Configured'], self.tcp_accel_configured)

            self.step.genStep('Verify the domain traffic Network Memory[%s] in the flow details' % self.network_memory)
            self.step.genInfo("Actual Network Memory: %s. Expected Network Memory: %s" % (json_data['Network Memory'], self.network_memory))
            assert_equal(json_data['Network Memory'], self.network_memory)

            # Removed this check due to VXOA-66603, CIFS is not supported in 9.3 onwards
            # self.step.genStep('Verify the domain traffic CIFS Acceleration Configured[%s] in the flow details' % self.cifs_accele_configured)
            # self.step.genInfo("Actual TCP Accel configured: %s. Expected TCP Accel configured: %s" % (json_data['CIFS Acceleration Configured'], self.cifs_accele_configured))
            # assert_equal(json_data['CIFS Acceleration Configured'], self.cifs_accele_configured)
            return True
        else: return False

    def __verifyQosInFlowDetails(self, json_data):
        sp_version = getApplianceVersion(self.spsessions[0], "first_3d_int")
        self.step.genInfo('Get spa version: %s' % sp_version)
        if sp_version > 814 or sp_version == 0:
            traffic_class = json_data['Traffic Class Configured']
        else:
            traffic_class = json_data['Traffic Class']
        self.step.genStep('Verify the flows details that QoS shows the correct traffic class number:%s' % self.traffic_class_number)
        self.step.genInfo("Actual traffic class number: %s. Expected traffic class number: %s" % (traffic_class, self.traffic_class_number))
        assert_equal(traffic_class, self.traffic_class_number)

        self.step.genStep('Verify the flows details that QoS shows the correct LAN DSCP Configured:%s' % self.lan_dscp_configured)
        self.step.genInfo("Actual LAN DSCP Configured: %s Expected LAN DSCP Configured: %s" % (json_data['LAN DSCP Configured'], self.lan_dscp_configured))
        assert_equal(json_data['LAN DSCP Configured'], self.lan_dscp_configured)

        self.step.genStep('Verify the flows details that QoS shows the correct WAN DSCP Configured:%s' % self.wan_dscp_configured)
        self.step.genInfo("Actual WAN DSCP Configured: %s Expected WAN DSCP Configured: %s" % (json_data['WAN DSCP Configured'], self.wan_dscp_configured))
        assert_equal(json_data['WAN DSCP Configured'], self.wan_dscp_configured)

    def sendOpensslCommand(self):
        self.step.genInfo('Clear the local DNS cache on tgb')
        self.tga['tgsess'].execute('/etc/init.d/nscd restart')
        self.step.genInfo("Using command:openssl s_client -connect %s:%s " % (self.server_name, self.port))
        self.tga['tgsess'].execute("openssl s_client -connect %s:%s > /tmp/openssl_output.txt &" % (self.server_name, self.port))
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)
        self.step.genInfo("%s" % self.tga['tgsess'].execute("cat /tmp/openssl_output.txt"))

    def __verifyLogNoErr(self):
        self.step.genStep("Check /var/log/messages on appliance, verify there aren't any sysd & tunneld errors.")
        response = self.spsessions[0].execute("show log matching 'sysd.ERR'").splitlines()
        response = [x for x in response if "show log matching" not in x and x != '']
        assert_false(response)

    def __generateTgIp(self,ip_sp):
        return '.'.join(re.split(r'\.',ip_sp)[0:3]) + ".0"

    def deleteAllACLPolicies(self):
        for i,spsession in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep('Delete ACL policy on appliance %s' % app)
            response = spsession.execute("show access-list")
            acl = re.findall(r'ACL (.*) configuration', response)
            list(map(lambda x: spsession.execute("no access-list %s" % x), acl))

    def verifyFlowsDetails(self):
        if compareApplianceVersion(self.spsessions[1], '9.5.2'):
            assert_true(self.verifyFlowsDetailsPolicySection(priority='Enforce Return Path',other_app='yes'))

    def abortOpensslFlows(self):
        self.step.genStep('Abort send traffics by command: killall openssl')
        self.tga['tgsess'].execute('killall -9 openssl')

    def restoreDnsServerName(self):
        #sed -i 's/<redacted-ip>/<redacted-ip>/g' /etc/resolv.conf
        pass

    def splitOptons(self, opton_list):
        tempList = []
        for optionStr in opton_list:
            if optionStr.find('-') > 0:
                optons = optionStr.split('-')
                startOption = int(optons[0])
                endOption = int(optons[1])
                for i in range(startOption, endOption+1):
                    tempList.append(i)
            else:
                tempList.append(optionStr)
        return tempList

    def configNATInbound(self):
        self.step.genStep('Config NAT inbound rules on appliance B')
        sess = self.spsessions[1]
        sess.execute(('nat-map map1 10 match matchstr src_ip:%s/32,dst_ip:0.0.0.0/0')  % self.tga_eth1_ip)
        sess.execute('nat-map map1 10 set nat-type source-nat direction inbound nat-ip auto fallback disable')

    def deleteNATInbound(self):
        self.step.genStep('Delete NAT inbound rules on appliance B')
        sess = self.spsessions[1]
        sess.execute('no nat-map map1 10')

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.abortOpensslFlows()
            self.step.genStep('Delete route policy on both appliance')
            deleteRoutePolicies(self.spsessions[0])
            deleteRoutePolicies(self.spsessions[1])
            deleteQoSPolicies(self.spsessions[0])
            deleteQoSPolicies(self.spsessions[1])
            deleteOptPolicies(self.spsessions[0])
            deleteOptPolicies(self.spsessions[1])
            #self.__enableLocalSubnets('disable')
            self.deleteAllACLPolicies()
            self.__disableSaaSServices()
            self.deleteNATInbound()
            #resetTunnel(self.spsessions, self.sps)
            self.restoreDnsServerName()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)



