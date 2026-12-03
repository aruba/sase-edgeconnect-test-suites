'''
Created on 20/04/2020

@author: <redacted-email>
'''
# coding=utf-8
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.cli_dependency import *
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from api.common.generatetraffic import *
from session import *
import lab_credentials
from api.common.tShark import *
from .xmlParse import *
import re
import pexpect
import os
import time



class FlowExport(SystemVxoaVRFTemp,FlowsHelpers):

    """
    Configure appliance to export data to IPFIX collector
    start/abort tshark to capture pcap and conevert to pdmdl in tg
    scp converted pdml file for analysis
    get interfcae name and id mapping from appliance
    send ping , tcp and udp traffic
    get actual cflow from pdml and comapre with expected data
    """
    def init(self):
        pass


    def setUp(self):

        self.step = StepGenerator(self.__class__.__doc__)
        self.vrf_init()
        self.gms_rest = GmsRest()
        self.step.genInfo("Get overlays")
        result = self.gms_rest.getApplyOverlays()

        if len(result) == 0:
            self.step.genInfo("creating default overlay and apply if there is no ov present")
            ol = {"name": "Testol",
                  "topology": {"topologyType": 1, "hubs": [], "useRegions": False, "externalHubs": []},
                  "match": {
                      "overlayAcl": "{\"data\":{\"Overlay_Testol\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
                  "wanPorts": {"primary": ["1"], "backup": [], "multiCrossConnect": {}, "secondary": []},
                  "bondingPolicy": 2,
                  "internetPolicy": {"policyList": ["local_breakout"],
                                     "localBreakout": {"primary": ["2"], "backup": []}, "pathLoad": 1,
                                     "serviceLevelObjective": 1, "brownoutLossThreshold": 0,
                                     "brownoutLatencyThreshold": 0, "brownoutJitterThreshold": 0,
                                     "bandwidthThreshold": 80, "excludeBrownoutLinks": False}}
            id = self.gms_rest.addOverlay(ol)
            self.gms_rest.addApplyOverlays(overlayid=id)

        self.params = {}
        self.tcpTrafficType = ""

        self.init()

        self.sp_name = ['ntiwari-ecva', 'ntiwari-ecvb']
        self.sps = []
        self.step.genInfo("Fetching the appliance from testbed")
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
            self.step.genInfo( " *** *** *** ")
            self.step.genInfo ("%s" % self.sps[0])

        self.step.genInfo("creating session with appliance")
        self.spsession = ApplianceSession(self.sps[0])
        self.spbsession = ApplianceSession(self.sps[1])
        self.step.genInfo("creating -spsshell session with appliance")
        self.spsession_shell= Appliance_Shell(self.sps[0])

        self.step.genInfo("Fetching TGs from testbed")
        #self.tgs = createAllTgInfos()
        self.tgs = createSpecificTgInfos(["tga2", "tgb2","tga", "tgb"])

        self.step.genInfo("Fetching WANEM IPs from testbed")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.wanIpeth1 = self.tb_para['WANEM_DPIP1']
        self.wanIpeth2 = self.tb_para['WANEM_DPIP2']
        self.wanem_sess = {}

        self.step.genInfo("tShark obj for initiating \ aborting tshark session on TG")
        self.tsharkobj = tshark(self.tgs[3]['tgsess'])

        self.step.genInfo("Fetching interface name and ID mapping")
        self.interface = self.getApplianceInterfaceDetails()


    def start_tshark(self,intf = 'any',portfilter='"port 2055"'):
        self.tsharkobj.startTsharkWithProtoFilter(intf,portfilter)

    def stop_tshark(self):
        self.tsharkobj.abortTshark()

    def config_flowExport(self,params={}):
        netF1 = {}
        if params == {}:
            netF1 = {
                "active_timeout": 1,
                "collector_type1": "ipfix-udp",
                "collector_type2": "ipfix-udp",
                "if_wan_tx": True,
                "enable": True,
                "ipaddr1": (lab_credentials.get('ip_2151')),
                "if_lan_rx": True,
                "ipaddr2": ("0.0.0.0"),
                "if_lan_tx": True,
                "if_wan_rx": True,
                "ipfix_tmplt_rfrsh_t": 1,
                "port1": 2055,
                "port2": 2055,
                "optional_ies": {"app_perf_ies": False, "zbf_ies": False}
            }

        netF1.update(params)
        appliancePostBySp(RestURL.NETFLOW, netF1, self.sps[0])

    def remove_netFlow_SP1(self):
        nonetF = {
            "active_timeout": 1,
            "collector_type1": "ipfix-udp",
            "collector_type2": "ipfix-udp",
            "if_wan_tx": True,
            "enable": False,
            "ipaddr1": ("0.0.0.0"),
            "if_lan_rx": False,
            "ipaddr2": ("0.0.0.0"),
            "if_lan_tx": False,
            "if_wan_rx": False,
            "ipfix_tmplt_rfrsh_t": 10,
            "port1": 2055,
            "port2": 2055,
            "optional_ies": {"app_perf_ies": False, "zbf_ies": False}
        }
        appliancePostBySp(RestURL.NETFLOW, nonetF, self.sps[0])

    def scpfile_from_tg(self,filename , path):
        command = "scp -r "  + self.tgs[3]['login'] + "@" + self.tgs[3]['mgmt_addr'] + ":" + path + " " + filename
        child = pexpect.spawn(command,timeout=180)
        self.step.genInfo('cmd %s' %(command))
        i = child.expect(['assword:', r"yes/no"], timeout=60)
        if i == 0:
            child.sendline(self.tgs[1]['password'])
        elif i == 1:
            child.sendline("yes")
            child.expect("assword:", timeout=60)
            child.sendline(self.tgs[1]['password'])
        data = child.read()
        child.close()


    def getApplianceInterfaceDetails(self):
        self.step.genInfo('Using "ip link show" command in shell of evca')
        self.step.genInfo('get interface name and ID mapping(which IPFIX record contains ')
        response = self.spsession_shell.execute("ip link show")
        m = re.findall(r'(\d+):\s?(\w+):\s?<',response)
        interfaceMap = {}
        for i in m:
            if ('lan0' in i or 'sp_wan' in i or 'sp_lan' in i or 'wan0' in i or 'wan1' in i or 'lan1' in i or 'lan2' in i):
                interfaceMap[i[1]] = i[0]
        return interfaceMap


    def issubset(self,dict1,dict2):
        '''
        compares dictinory
        :param dict1:
        :param dict2:
        :return:
        '''
        res = all(dict1.get(key, None) == val for key, val in list(dict2.items()))
        return res

    def comapreflows(self,expectedFlowDict,ActualFlowDict):
        isflowexisted = True
        self.step.genInfo('Comapre actual flow with expected flow')
        for i in expectedFlowDict:
            for j in ActualFlowDict:
                if self.issubset(j,i):
                    #self.step.genStep("Expected flow matches with Actual flow")
                    ActualFlowDict.remove(j)
                    break
            else:
                isflowexisted = False
                self.step.genStep("FAIL: Expected flow %s doesnt matches with any of Actual flow %s" % (i , j))
        return isflowexisted

    def verify_flow_export(self,expectedFlowDict,traffic_type='icmp_tunnel',temp_id ='id=768'):

        self.step.genInfo("Waiting for flow to get exported")
        time.sleep(120)

        self.step.genStep("Stop packet capture on collector[TGB]")
        self.stop_tshark()

        self.step.genInfo("Convert pcap file to pdml")
        pdmlfile = self.tsharkobj.convertToXml()

        self.step.genInfo("SCP pdml file for analysis")
        self.scpfile_from_tg(pdmlfile, pdmlfile)

        self.step.genInfo("Extract cflow info from pdml belongs to Template ID:[%s]" %(temp_id))
        if traffic_type == 'icmp_tunnel':
            flows, value = getflows(pdmlfile, self.tgs[2]['datapath_ip'], self.tgs[3]['datapath_ip'])

        elif traffic_type == 'icmp_passthroughtunnel':
            flows, value = getflows(pdmlfile, self.tgs[2]['datapath_ip'], (lab_credentials.get('ip_0385')))

        elif traffic_type == 'icmp_passthrough':
            flows, value = getflows(pdmlfile, self.tgs[2]['datapath_ip'], self.wanIpeth1)

        elif traffic_type == 'tcp_tunnel':
            flows, value = getflows(pdmlfile, self.tgs[2]['datapath_ip'], self.tgs[3]['datapath_ip'],temp_id)

        elif traffic_type == 'tcp_passthroughtunnel':
            flows, value = getflows(pdmlfile, self.tgs[2]['datapath_ip'],self.google_ip,temp_id)

        elif traffic_type == 'tcp_passthrough':
            flows, value = getflows(pdmlfile, self.tgs[2]['datapath_ip'],self.wanIpeth1,temp_id)

        elif traffic_type == 'udp_tunnel':
            flows, value = getflows(pdmlfile, self.tgs[2]['datapath_ip'], self.tgs[3]['datapath_ip'],temp_id)

        elif traffic_type == 'udp_passthrough':
            flows, value = getflows(pdmlfile, self.tgs[2]['datapath_ip'],self.wanIpeth1,temp_id)

        elif traffic_type == 'udp_passthroughtunnel':
            flows, value = getflows(pdmlfile, self.tgs[2]['datapath_ip'],(lab_credentials.get('ip_0385')),temp_id)

        elif traffic_type == 'tcp_tunnel_selfGen':
            flows, value = getflows(pdmlfile,self.tb_para['ecva-lan0-ip'], self.tgs[2]['datapath_ip'], temp_id)

        self.mergeflows(list(value.values()))


        self.step.genInfo("actual flows %s" %(list(value.values())))
        flowMatch = self.comapreflows(expectedFlowDict, list(value.values()))

        assert_true(flowMatch)

        if flowMatch:
            self.step.genStep("Pass: ALl CFLOWS exported successfully")

        os.remove(pdmlfile)

        return flows, value

    def mergeflows(self,actualFlow):
        merged_flow = []
        i = 0
        actualflowLen = len(actualFlow)
        while i < actualflowLen:
            print(i, actualflowLen)
            j = i + 1
            while j < actualflowLen:
                print(i, j, actualflowLen)
                nextflow = actualFlow[j]
                if actualFlow[i]['cflow.srcaddr'] == nextflow['cflow.srcaddr'] and actualFlow[i]['cflow.dstaddr'] == \
                        nextflow['cflow.dstaddr'] and actualFlow[i]['cflow.protocol'] == nextflow[
                    'cflow.protocol'] and \
                        actualFlow[i]['cflow.appl_name'] == nextflow['cflow.appl_name'] and actualFlow[i][
                    'cflow.flow_id'] == nextflow['cflow.flow_id'] and \
                        actualFlow[i]['cflow.outputint'] == nextflow['cflow.outputint'] and actualFlow[i][
                    'cflow.inputint'] == nextflow['cflow.inputint']:
                    print("Inside if", i, j)
                    actualFlow[i]['cflow.packets'] = actualFlow[i]['cflow.packets'] + nextflow['cflow.packets']
                    actualFlow[i]['cflow.octets'] = actualFlow[i]['cflow.octets'] + nextflow['cflow.octets']
                    actualFlow.remove(nextflow)
                    actualflowLen = actualflowLen - 1
                else:
                    j = j + 1
            i = i + 1
        return actualFlow





    def verify_TCP_app_delay_stats(self,RestFlowDict,flowvalues ):
        values = flowvalues
        count = 0
        allowed_error = 0.05

       #
        actulDict = {}
        for flow in values:
            for val in values[flow]:
                if ('Enterprise Private entry: (Ecorg Systems, Inc.) Type 11: Value (hex bytes)' in val) or \
                   ('Enterprise Private entry: (Ecorg Systems, Inc.) Type 12: Value (hex bytes)' in val) or\
                   ('Enterprise Private entry: (Ecorg Systems, Inc.) Type 13: Value (hex bytes)' in val) or \
                   ('Enterprise Private entry: (Ecorg Systems, Inc.) Type 15: Value (hex bytes)' in val) or \
                   ('Enterprise Private entry: (Ecorg Systems, Inc.) Type 16: Value (hex bytes)' in val):
                    values[flow][val]=round(float(int(values[flow][val],16))/1000 , 2)

                    if (abs(values[flow][val] - RestFlowDict['Enterprise Private entry: (Ecorg Systems, Inc.) Type 11: Value']) <= allowed_error) or \
                       (abs(values[flow][val] - RestFlowDict['Enterprise Private entry: (Ecorg Systems, Inc.) Type 12: Value']) <= allowed_error) or \
                       (abs(values[flow][val] - RestFlowDict['Enterprise Private entry: (Ecorg Systems, Inc.) Type 13: Value']) <= allowed_error) or \
                       (abs(values[flow][val] - RestFlowDict['Enterprise Private entry: (Ecorg Systems, Inc.) Type 15: Value']) <= allowed_error) or \
                       (abs(values[flow][val] - RestFlowDict['Enterprise Private entry: (Ecorg Systems, Inc.) Type 16: Value']) <= allowed_error):
                        count = count + 1
        assert_equal(count, 20)



    def sendTrafficAndGetRestFlows(self,traffic_type='icmp_tunnel',rebootVerification = False):
        self.step.genStep("Start packet capture on collector[TGB]")
        self.start_tshark('eth0')
        if rebootVerification == True:
            pass
        else:
            self.step.genStep("Configure flow export on Applaince")
            self.config_flowExport(params=self.params)
            time.sleep(60)

        self.flowdetails = []
        if traffic_type == 'icmp_tunnel':
            self.step.genStep("ping TGA to TGB, send 1 ping packet")
            ping(self.tgs[2], self.tgs[3], '-c 1')
            self.flowdetails = self.getFlowDetailRest(self.tgs[2]['datapath_ip'], self.tgs[3]['datapath_ip'], '0', self.sps[0])

        elif traffic_type == 'icmp_passthroughtunnel':
            self.step.genStep(("ping TGA to " + lab_credentials.get('ip_0385') + ", send 1 ping packet"))
            self.tgs[2]['tgsess'].execute(("ping " + lab_credentials.get('ip_0385') + " -c 1"))
            self.flowdetails = self.getFlowDetailRest(self.tgs[2]['datapath_ip'],(lab_credentials.get('ip_0385')), '0', self.sps[0])

        elif traffic_type == 'icmp_passthrough':
            self.step.genStep("ping TGA to wan emulator, send 1 ping packet")
            self.tgs[2]['tgsess'].execute("ping %s -c 1" %(self.wanIpeth1))
            self.flowdetails = self.getFlowDetailRest(self.tgs[2]['datapath_ip'],self.wanIpeth1, '0', self.sps[0])

        elif traffic_type == 'tcp_tunnel':
            self.step.genStep("TCP Tunnel Traffic")
            if self.tcpTrafficType != "SSH":
                self.sendTrafficsOnPortsByIperf1(self.tgs[3], self.tgs[2], ['50001'], bytes ='10K')
                time.sleep(5)
                self.flowdetails = self.getFlowDetailRest(self.tgs[2]['datapath_ip'], self.tgs[3]['datapath_ip'],
                                                          '50001', self.sps[0])
                abortSendTrafficsByIperf(self.tgs[3], self.tgs[2])
            else:
                #sshLogin(self.tgs[2], self.tgs[3])
                self.tgs[2]['tgsess'].execute('sshpass -p %s ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no %s@%s'
                               % (lab_credentials.get('root_password'), 'root', self.tgs[3]['datapath_ip']), timeout=20)
                time.sleep(60)
                self.flowdetails = self.getFlowDetailRest(self.tgs[2]['datapath_ip'], self.tgs[3]['datapath_ip'],'22', self.sps[0])
                #self.tgs[2]['tgsess'].execute('exit')


        elif traffic_type == 'tcp_passthroughtunnel':
            self.step.genStep("TCP passthroughtunnel")
            self.google_ip = self.__getIPbyDomainName(self.tgs[2]['tgsess'], "www.google.com")
            self.tgs[2]['tgsess'].execute("rm -f index.html")
            self.tgs[2]['tgsess'].execute('nohup wget --limit-rate=1k https://www.google.com -O index.html &', timeout=1)
            time.sleep(120)
            self.flowdetails = self.getFlowDetailRest(self.tgs[2]['datapath_ip'], self.google_ip,'443', self.sps[0])

        elif traffic_type == 'tcp_passthrough':
            # Create Wan imulater session
            wanem = Wan_Emulator(ApMgmGlobals.getTestbed().WEs()[0])
            self.wanem_sess['tgsess'] = wanem
            self.wanem_sess['datapath_ip'] = self.wanIpeth1
            if self.tcpTrafficType != "SSH":
                self.step.genStep("TCP passthrough")
                self.sendTrafficsOnPortsByIperf1(self.wanem_sess, self.tgs[2], ['50001'], bytes='10K')
                self.flowdetails = self.getFlowDetailRest(self.tgs[2]['datapath_ip'], self.wanIpeth1,'50001', self.sps[0])
                abortSendTrafficsByIperf(self.wanem_sess, self.tgs[2])
            else:
                self.tgs[2]['tgsess'].execute('sshpass -p %s ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no %s@%s'
                               % (lab_credentials.get('root_password'), 'root',self.wanem_sess['datapath_ip']), timeout=20)
                time.sleep(60)
                self.flowdetails = self.getFlowDetailRest(self.tgs[2]['datapath_ip'], self.wanem_sess['datapath_ip'],'22', self.sps[0])
                #self.tgs[2]['tgsess'].execute('exit')

        elif traffic_type == 'udp_tunnel':
            self.step.genStep("UDP Tunnel Traffic")
            self.sendTrafficsOnPortsByIperf1(self.tgs[3], self.tgs[2], ['54665'],protocol='UDP', bytes='10K')
            time.sleep(5)
            self.flowdetails = self.getFlowDetailRest(self.tgs[2]['datapath_ip'], self.tgs[3]['datapath_ip'],'54665', self.sps[0])
            abortSendTrafficsByIperf(self.tgs[3], self.tgs[2])

        elif traffic_type == 'udp_passthrough':
            self.step.genStep("UDP passthrough")
            #Create Wan imulater session
            wanem = Wan_Emulator(ApMgmGlobals.getTestbed().WEs()[0])
            self.wanem_sess['tgsess'] = wanem
            self.wanem_sess['datapath_ip'] = self.wanIpeth1
            self.sendTrafficsOnPortsByIperf1(self.wanem_sess, self.tgs[2], ['54665'],protocol='UDP', bytes='10K')
            time.sleep(3)
            self.flowdetails = self.getFlowDetailRest(self.tgs[2]['datapath_ip'], self.wanIpeth1,'54665', self.sps[0])
            abortSendTrafficsByIperf(self.wanem_sess, self.tgs[2])


        elif traffic_type == 'udp_passthroughtunnel':
            self.step.genStep("UDP passthroughtunnel")
            self.tgs[2]['tgsess'].execute(('dig @' + lab_credentials.get('ip_0385') + ' www.google.com'))
            time.sleep(14)
            self.flowdetails = self.getFlowDetailRest(self.tgs[2]['datapath_ip'], (lab_credentials.get('ip_0385')),'53', self.sps[0])

        elif traffic_type == 'tcp_tunnel_selfGen':
            #sshLogin(self.tgs[2], self.tgs[3])
            self.spsession_shell.execute('sshpass -p %s ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no %s@%s'
                               % (lab_credentials.get('root_password'), 'root', self.tgs[2]['datapath_ip']), timeout=20)
            time.sleep(60)
            self.flowdetails = self.getFlowDetailRest( self.tb_para['ecva-lan0-ip'], self.tgs[2]['datapath_ip'],'22', self.sps[0])
            #self.tgs[2]['tgsess'].execute('exit')


    def getFlowDetailRest(self, src_ip, dst_ip, port, sp):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        :param src_ip:
        :param dst_ip:
        :param port:
        :param sp:
        :return:
        """
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        if port == '0' or port == '54665' or port == '53' or port == '22':
            flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        else:
            flows = applianceGetBySp(RestURL.FLOWS_S2 %(port), sp)['flows']
        self.step.genInfo(flows)

        flow = \
            [x for x in flows if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])][0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
        self.step.genInfo(raw_info)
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
        self.step.genInfo("Flow Detail Rest info: %s" % flows)
        return details

    def deleteMultiSpsRoutePoliciesByRest(self,sps):
        mapName = 'map1'
        url = RestURL.ROUTE_MAPS
        restData = applianceGetBySp(url, sps)
        url = RestURL.ROUTE_MAP_DELETE
        dData = {}
        dData['map1'] = dict()
        for key, val in restData['data']['map1']['prio'].items():
            if key == '10'  :
                dData['map1'].update({key: val})
        appliancePostBySp(url, dData, sps)


    def addpolicyroute(self, sp=None, spsession=None, tunnel="", map="map1"):
        self.step.genStep("Add policy route for tunnels.")
        spsession.execute("en")
        spsession.execute("no cli session paging enable")
        response = spsession.execute("show tunnel brief")
        assert_true(tunnel in response, "Expected Tunnel not found")
        pattern = 'Tunnel ' + tunnel + r'.*'
        tun_name = re.search(pattern, response).group()
        tun_id = ((tun_name.split(" ")[1]).split("(")[1]).split(")")[0]
        policyroute_data = {
            "options": {
                "merge": "true",
                "activeMap": map,
                "templateApply": "false"
              },
              "data": {
                map: {
                  "self": map,
                  "prio": {
                    "10": {
                      "self": 10,
                      "comment": "",
                      "gms_marked": "false",
                      "match": {
                        "0": {
                          "self": 0,
                          "acl": ""
                        }
                      },
                      "set": {
                        "0": {
                          "self": 0,
                          "auto_ena": "false",
                          "auto_mod": "default",
                          "auto_overlay": 0,
                          "auto_prefif": "none",
                          "down_action": "pass-through",
                          "drop_ena": "false",
                          "passthru_ena": "false",
                          "passthru_shape_ena": "true",
                          "peer": "",
                          "tun_pri": tun_id
                        }
                      }
                    }
                  }
                }
              }
            }
        appliancePostBySp(RestURL.ROUTE_MAPS, policyroute_data, sp)


    def sendTrafficsOnPortsByIperf1(self,server_tg_infos, client_tg_infos, ports, protocol='tcp', bytes = '1000'):
        server_ip = server_tg_infos['datapath_ip']
        client_ip = client_tg_infos['datapath_ip']
        # server - start the iperf on server in UDP/TCP mode.
        for port in ports:
            if protocol == 'UDP':
                server_tg_infos['tgsess'].execute("nohup iperf -s -u -p %s &" % (port))
            else:
                server_tg_infos['tgsess'].execute("nohup iperf -s -p %s &" % (port))

        self.step.genInfo("iperf server side started in udp/tcp mode.")
        # Client - start the iperf on client in UDP mode.
        for port in ports:
            if protocol=='UDP':
                cmd = "nohup iperf -c %s -u -p %s -B %s -n %s" % (server_ip,port,client_ip,bytes)
            else:
                cmd = "nohup iperf -c %s -p %s -B %s -n %s" % (server_ip,port,client_ip,bytes)

            client_tg_infos['tgsess'].execute(cmd)
        self.step.genInfo("iperf client side started in udp/tcp mode")

    def __getIPbyDomainName(self, sess, domain_name=""):
        ipPattern = re.compile('\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}')
        if re.match(ipPattern, domain_name):
            return domain_name
        else:
            output = sess.execute("ping %s -c 3" % domain_name)
            ret = re.findall(ipPattern, output)
            if len(ret) > 0:
                return ret[0]
            else:
                return domain_name

    def tearDown(self):
        self.step.genStep('Restore all settings.')
        self.remove_netFlow_SP1()
        clearAllTgInfos(self.tgs)
        self.spsession.close()
        self.spbsession.close()
        self.spsession_shell.close()
        #self.step.genInfo('******* Clear flows table')
        #appliancePostBySp(RestURL.FLOW_RESET, self.sps[0])
