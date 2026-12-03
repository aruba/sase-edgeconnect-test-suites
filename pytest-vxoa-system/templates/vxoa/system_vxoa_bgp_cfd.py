import lab_credentials
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.cli_dependency import *
from api.common.vrcli import *
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
import re
import time
import json


class SystemVxoaBGPCFD(SystemVxoaTemp):
    """
    author:vnatarajan
    """

    def init(self):
        pass

    def setUp(self):
        self.base_init()
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.spsessions = self.allspsessions
        self.vr_names=self.drive_data['VR_list']
        self.tg_names=self.drive_data['tg_list']
        self.init()
        if self.vr_names != []:
            self.vrs = createSpecificVRInfo(self.vr_names)
        if self.tg_names != []:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        self.BGPCli = BGPCli(self.sps, self.spsessions)

    def before(self):
        pass

    def after(self):
        pass

    def configbgp(self, appliance, **data):
        d={'rtr_id': (lab_credentials.get('ip_2633')), 'graceful_restart_en': 'false', 'enable': 'true', 'enable_gms_marked': 'false', 'max_restart_time': 120, 'log_nbr_msgs': 'true', 'remote_as_path_advertise': 'true', 'asn': 100, 'stale_path_time': 150}
        if data != {}:
            d.update(data)
        url='bgp/config/system'
        o=appliancePostBySp(url,d,appliance)
        self.step.genStep("{}".format(o))
        return True

    def ConfigBGPNeighbour(self, appliance, **data):
        url= '/bgp/config/neighbor'
        o=applianceGetBySp(url,appliance)
        logging.info("Current BGP neighbour configuration:\n{}".format(o))
        x={'enable': 'true', 'rtmap_inbound': 'default_rtmap_bgp_inbound_br',  'next_hop_self': 'false', 'password': '', 'gms_marked': 'false', 'ka': 30, 'hold': 90,  'lcl_interface': 'any', 'self': '', 'rtmap_outbound': 'default_rtmap_bgp_outbound_br', 'remote_as': 200, 'type': 'Branch'}
        if data != {}:
            if data.get('n_ip')!=None:
                x.update(data)
                x.update({'self' : x['n_ip']})
                del x['n_ip']
            else:
                x.update(data)
        d={}
        d[x['self']]=x
        o.update(d)
        self.step.genStep("BGP neighbour configuration to be configured:\n{}".format(o))
        o=appliancePostBySp(url,o,appliance)
        self.step.genStep("{}".format(o))
        return True

    def GetBGP(self, appliance):
        url= '/bgp/config/system'
        d=applianceGetBySp(url,appliance)
        return d

    def GetBGPstatus(self, appliance):
        d=applianceGetBySp(RestURL.BGP_STATE,appliance)
        return d

    def DisableBGP(self, appliance):
        d=self.GetBGP(appliance)
        d.update(enable='false')
        self.configbgp(appliance,**d)

    def DeleteBGPNeighbor(self, appliance, neighbor):
        url='bgp/config/neighbor/{}'.format(neighbor)
        o=applianceRestDeleteBySp(url,appliance)
        self.step.genStep("{}".format(o))
        return True

    def BgpNeighbour(self, appliance=None):
        if appliance == None:
            appliance=self.spsessions[0]
        k=["Local IP", "Nbr IP",  "Router ID", "ASN", "State"]
        p='(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)'
        r={}
        o=appliance.execute('show bgp neighbors')
        o=re.findall(p+'[ ]+'+p+'[ ]+'+p+'[ ]+[0-9]+[ ]+[a-zA-Z ]+',o)
        if o == []:
            return r
        for x in o:
            a=x.split()
            if len(a) > 5:
                a.insert(4,' '.join(a[4:len(a)]))
            r[a[1]]=dict(list(zip(k,a)))
        logging.info("{}".format(r))
        return r

    def ValidateBGPStatus(self,Nbr_IP,appliance=None,exp_state='Established',retry=10,wait=6):
        if appliance == None:
            appliance=self.spsessions[0]
        while(retry>0):
            o=self.BgpNeighbour(appliance)
            if o == {} or o.get(Nbr_IP) == None or o[Nbr_IP]['State'] != exp_state: 
                time.sleep(6)
                retry=retry-1
                continue
            self.step.genStep("BGP peering state is as expected with {}".format(Nbr_IP))
            return True
        else:
            logging.info("BGP peering state is not as expected with {}. Expected: {}\nActual o/p: {}".format(Nbr_IP,exp_state,o))
            return False

    def ConfigVR(self,cmd,VR=None):
        if VR==None:
            VR=self.vrs[0]
        self.step.genStep('CLI cmd to be configured:{}'.format(cmd))
        VR['vr_sess'].execute('config terminal')
        for c in cmd:
            o=VR['vr_sess'].execute(c)
            logging.info('{}'.format(o))

    def ConfigOSPFVR(self,cmd,VR=None):
        if VR==None:
            VR=self.vrs[0]
        self.step.genStep('CLI cmd to be configured:{}'.format(cmd))
        VR['vr_sess'].execute('config terminal')
        for c in cmd:
            o=VR['vr_sess'].execute(c)
            logging.info('{}'.format(o))
                
    def clear_bgp(self,VR):
        VR['vr_sess'].execute('terminal length 0')
        o=VR['vr_sess'].execute('show running-config | sec bgp')
        r=re.search('router bgp [0-9]+',o)
        if r != None:
            self.ConfigVR(['no '+r.group(),'exit'],VR)

    def clear_ospf(self,VR):
        VR['vr_sess'].execute('terminal length 0')
        o=VR['vr_sess'].execute('show running-config | sec ospf')
        r=re.search('router ospf [0-9]+',o)
        if r != None:
            self.ConfigVR(['no '+r.group(),'exit'],VR)

    def show_vr_config(self,VR):
        for cmd in ['terminal length 0', 'show running-config | sec bgp', 'show running-config | sec route-map']:
            o=VR['vr_sess'].execute(cmd)
            logging.info('{}'.format(o))

    def Get_routes(self,appliance):
        if appliance is None:
            appliance=self.sps[0]
        o = getGmsRestSession(GmsRestURL.APPLIANCE)
        #Find hostname
        h= re.search('hostname ([^\r\n]+)', appliance['init_script'])
        if h == None:
            self.step.genStep("Failed to find hostname from init_script")
            return {}
        h= h.group(1)
        r=[x['nePk'] for x in o if h == x['hostName']]
        if len(r) != 1:
            return {}
        o=getGmsRestSession('subnets/all?nePk={}'.format(r[0]))
        return o
    
    def verify_routes(self,appliance,prefix,retry=10,wait=6,**data):
        if appliance is None:
            appliance=self.sps[0]
        while (retry > 0):
            subnet=self.Get_routes(appliance)
            if subnet.get('subnets') == None:
                retry=retry-1
                time.sleep(wait)
                continue
            if subnet['subnets'].get('NotSupported') != None:
                p=subnet['subnets']['NotSupported']['entries']
            else:
                p=subnet['subnets']['0']['entries']
            n=[x for x in p if str(x['state']['prefix']) == prefix]
            if len(n) == 0:
                logging.info('Prefix {} not found in routes'.format(prefix))
                retry=retry-1
                time.sleep(wait)
                continue
            elif data=={}:
                self.step.genStep("Prefix:{} found in route table".format(prefix))
                logging.info("route entries:{}".format(n))
                return True
            else:
                logging.info('Route entries for prefix:{}\n{}'.format(prefix,n))
                logging.info('Expected parameter:{}'.format(data))
                for x in n:
                    x=x['state']
                    for k in list(data.keys()):
                        if x.get(k) != None and str(x[k]) == str(data[k]):
                            continue
                        break
                    else:
                         self.step.genStep("Prefix:{} found in route table and having expected parameter:{}".format(prefix,data))
                         return True
                retry=retry-1
                logging.info("Route entries for prefix:{}\n{}".format(prefix,n))
                logging.info("Prefix {} doesn't have expected parameter:{}".format(prefix,data))
                logging.info("Wait for {} sec and retry".format(wait))
                time.sleep(wait)
        if 'n' not in locals() or len(n) == 0:
            self.step.genStep("Prefix {} is not found in roue table".format(prefix))
            logging.info('Route table: {}'.format(subnet))
        else:
            self.step.genStep("Prefix {} doesn't have expected parameter:{}".format(prefix,data))
        return False
             
    def delete_BGPInboundRouteMap(self,sp_idx,rt_map=None): 
        rtmap_inbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, self.sps[sp_idx])
        logging.info("rtmap_inbound(get): %s" % rtmap_inbound)
        confgurd_rt_mp=list(rtmap_inbound.keys())
        if rt_map == None:
            exp_list=["default_rtmap_bgp_inbound_pe", "default_rtmap_bgp_inbound_br"]
        else:
            exp_list=[x for x in confgurd_rt_mp if x not in rt_map]
        for key in list(rtmap_inbound.keys()):
            if key not in exp_list:
                rtmap_inbound.pop(key)
        logging.info("rtmap_inbound(post): %s" % rtmap_inbound)
        ret_bgp_in = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, rtmap_inbound, self.sps[sp_idx])
        logging.info("ret_bgp_in: %s" % ret_bgp_in)
        time.sleep(5)

    def delete_BGPOutboundRouteMap(self,sp_idx,rt_map=None):
        rtmap_outbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[sp_idx])
        logging.info("rtmap_outbound(get): %s" % rtmap_outbound)
        confgurd_rt_mp=list(rtmap_outbound.keys())
        if rt_map == None:
            exp_list=["default_rtmap_bgp_outbound_br", "default_rtmap_bgp_outbound_pe"]
        else:
            exp_list=[x for x in confgurd_rt_mp if x not in rt_map]
        for key in list(rtmap_outbound.keys()):
            if key not in exp_list:
                rtmap_outbound.pop(key)
        logging.info("rtmap_outbound(post): %s" % rtmap_outbound)
        ret_bgp_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, rtmap_outbound, self.sps[sp_idx])
        logging.info("ret_bgp_out: %s" % ret_bgp_out)
        time.sleep(5)

    def GetVrBGProute(self,VR):
        VR['vr_sess'].execute('terminal length 0')
        r=VR['vr_sess'].execute('show ip bgp')
        o=r.split('\n')
        ix=[i for i,v in enumerate(o) if re.search('Network[ ]+Next Hop[ ]+Metric',v)]
        if ix == [] or len(ix) == (ix[0]+1):
            self.step.genStep('Route table is empty. BGP Route table:\n{}'.format(r))
            return []
        t=o[ix[0]+1:]
        r=[]
        k=['Status_codes','Network','Next_Hop', 'Metric']
        for e in t:
            a=dict(list(zip(k,e.split()[0:4])))
            r.append(a)
        return r

    def verify_VR_routes(self,VR,prefix,retry=10,wait=6,skip_mask=False, **data):
        while (retry > 0):
            route=self.GetVrBGProute(VR)
            if route==[]:
                retry=retry-1
                time.sleep(wait)
                continue
            if skip_mask:
                n=[x for x in route if x['Network'].split('\\')[0] == prefix.split('\\')[0]]
            else:
                n = [x for x in route if x['Network'] == prefix]
            if len(n) == 0:
                logging.info('Network {} not found in routes'.format(prefix))
                logging.info('BGP route table:{}'.format(route))
                retry=retry-1
                time.sleep(wait)
                continue
            elif data=={}:
                self.step.genStep('Actual network {}'.format(n[0]))
                return True
            else:
                logging.info('Actual network {}'.format(n[0]))
                n=n[0]
                for k in list(data.keys()):
                    if n.get(k) != None and str(n[k]) == str(data[k]):
                        continue
                    else:
                         self.step.genStep('Either key {} not present or not matching with actual value.Expected:{}'.format(k,data[k]))
                         retry=retry-1
                         time.sleep(wait)
                         return False
            return True

    def GetASPath(self,VR,prefix):
        r=VR['vr_sess'].execute('show ip bgp')
        if prefix not in r:
            self.step.genStep('Prefix {} not found in bgp route table'.format(prefix))
            logging.info('route table\n{}'.format(r))
            return False
        else:
            o=r.split('\n')
            x=[v for i,v in enumerate(o) if re.search('Network[ ]+Next Hop[ ]+Metric',v)]
            p=x[0].find('Path')
            x=[v for i,v in enumerate(o) if re.search(prefix,v)]
            self.step.genStep('{}'.format(x))
            asp=re.search('[0-9 ]+',x[0][p:])
            if asp == None:
                self.step.genStep('No AS path found in route {}'.format(x[0]))
                return False
            return asp.group(0).strip()

    def ConfigSubnetshare(self, appliance, **data):
        d={"add_local_asn":'true',"add_local_communities":'false',"add_local_lan":'true',"add_local_metric":50,"add_local_wan":'true',"local_asn_filter":'false',"local_communities":"","rtmap_to_subshare":"default_rtmap_to_subsh"}
        if data != {}:
            d.update(data)
        if compareApplianceVersion(self.spsessions[self.sps.index(appliance)], (lab_credentials.get('ip_0388'))):
            x={"auto_subnet": {"vrf":{'0' : d}}}
        else:
            x={"auto_subnet": d }
        logging.info('{}'.format(x))
        o=appliancePostBySp(RestURL.SYSTEM, x, appliance)
        logging.info("{}".format(o))
        return True

    def ConfigureSubnetShareRoutemap(self,sp_idx,rt_map):
        rtmap_outbound = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.sps[sp_idx])
        logging.info("subsharertmap_outbound(get): %s" % rtmap_outbound)
        rtmap_outbound.update(rt_map)
        logging.info("subsharertmap_outbound(post): %s" % rtmap_outbound)
        o = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, rtmap_outbound, self.sps[sp_idx])
        logging.info("subsharertmap: %s" % o)
        time.sleep(5)

    def VRcheckGracefulRestart(self,VR,neigh,restart_time=120,stale_path_time=150):
        VR['vr_sess'].execute('terminal length 0')
        r=VR['vr_sess'].execute('show ip bgp neighbors {}'.format(neigh))
        logging.info(r)
        o=re.search('Remote Restart timer is ([0-9]+) seconds',r)
        if o == None:
            logging.info("Graceful restart is not enabled")
            return False
        #Pending: add logic to verify stale_path_time
        #elif str(restart_time) == o.group(1) and str(stale_path_time) == o.group(2):
        elif str(restart_time) == o.group(1):
            logging.info("Graceful restart timer value matched")
            return True
        else:
            logging.info("Graceful restart timer value is matched\nExpected:{},{}\nActual:{}".format(restart_time,stale_path_time,r))
            return False

    def GetApplianceBgproutetable(self,appliance):
        if appliance == None:
            appliance=self.spsessions[0]
        r=appliance.execute('show bgp route-table')
        o=r.splitlines()
        ix=[i for i,v in enumerate(o) if re.search('Prefix[ ]+Next Hop',v)]
        if ix == [] or len(o) == ix[0]+1:
            self.step.genStep('Route table is empty. BGP Route table:\n{}'.format(r))
            return []
        t=o[ix[0]+2:-1]
        r=[]
        k=['Prefix', 'Next_Hop_Addr', 'Peer_or_AFM_Idx', 'Peer_or_RTM', 'Best', 'ECMP', 'Active']
        for e in t:
            d=e.split()
            d.insert(6,d[6]+d[7])if len(d) == 8 else d
            a=dict(list(zip(k,d[0:7])))
            r.append(a)
        return r

    def verify_bgp_route_table(self,appliance,prefix,retry=10,wait=6,**data):
        while (retry > 0):
            route=self.GetApplianceBgproutetable(appliance)
            if route==[]:
                logging.info('BGP route table is empty. Retry')
                retry=retry-1
                time.sleep(wait)
                continue
            n=[x for x in route if x['Prefix'] == prefix]
            if len(n) == 0:
                logging.info('Network {} not found in BGP route table'.format(prefix))
                retry=retry-1
                time.sleep(wait)
                continue
            elif data=={}:
                self.step.genStep('BGP route table entry {}'.format(n))
                return True
            else:
                logging.info('BGP route table entry {}'.format(n))
                for x in n:
                    for k in list(data.keys()):
                        if x.get(k) != None and str(x[k]) == str(data[k]):
                            continue
                        break
                    else:
                         self.step.genStep("Prefix:{} found in route table and having expected parameter:{}".format(prefix,data))
                         return True
                retry=retry-1
                logging.info("Route entries for prefix:{}\n{}".format(prefix,n))
                logging.info("Prefix {} doesn't have expected parameter:{}".format(prefix,data))
                logging.info("Wait for {} sec and retry".format(wait))
                time.sleep(wait)
        if route == [] or len(n) == 0:
            self.step.genStep("Prefix {} is not found in BGP route table".format(prefix))
            logging.info('BGP Route table: {}'.format(route))
        else:
            self.step.genStep("Prefix {} doesn't have expected parameter:{}".format(prefix,data))
        return False

    def create_static_route(self, sp, subnet="", nhop=("0.0.0.0"), interface="default", metric="50", dir="ANY", gms_marked=False):
        self.step.genStep("Configure static route Subnet: {}, nhop: {}".format(subnet,nhop))
        json_data = { 
            "prefix": {
                subnet : {
                    "nhop": {
                        nhop : {
                            "interface": { 
                                interface : {
                                    "comment": "",
                                    "metric": metric, 
                                    "dir": dir, 
                                    "gms_marked": gms_marked 
                                }
                            }
                        }
                    }
                }
            }
        }
        rest_url = RestURL.SUBNETS3_CONFIGURED
        appliancePostBySp(rest_url, json_data, sp)

    def delete_static_routes(self, sp):
        json_data = {}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, sp) 

    def set_admindistance(self, appliance, data={}):
        url= '/adminDistance'
        o=applianceGetBySp(url,appliance)
        logging.info("Current adminDistance configuration:\n{}".format(o))
        o.update(data)
        o=appliancePostBySp(url,o,appliance)
        self.step.genStep("{}".format(o))
        return True
    
    def set_peer_priority(self, appliance, data={}):
        url= '/peerPriorityList/config'
        o=appliancePostBySp(url,data,appliance)
        self.step.genStep("{}".format(o))
        return True

    def ConfigEcmp(self, appliance, ecmp='true'):
        d={"ecmp_en":ecmp}
        logging.info('{}'.format(d))
        o=appliancePostBySp('bgp/config/system/global', d, appliance)
        logging.info("{}".format(o))
        return True

    def set_label(self, data={}):
        if data == {}:
            data={"wan":{"1":{"name":"MPLS","active":'true',"topology":0},"2":{"name":"Internet","active":'true',"topology":0},"3":{"name":"LTE","active":'true',"topology":0},"8":{"name":"MPLS2","active":'true',"topology":0},"9":{"name":"INET2","active":'true',"topology":0},"6":{"name":"MPLS1","active":'true',"topology":0},"7":{"name":"INET1","active":'true',"topology":0}},"lan":{"4":{"name":"Voice","active":'true',"topology":0},"5":{"name":"Data","active":'true',"topology":0}}}
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, data)

    def validate_loadbalance(self,flow_para,expected_routing):
        #flow_para=[{'expected' : None, 'loops' : 10, 'interval' : 10, 'ports' : None, 'protocol' : None, 'sp' : None, 'src_ip' : None, 'dst_ip' : None, 'dst_domain' : None, 'ended_flow' : False, 'end_time' : '5m']]
        #expected_routing={'WAN routing':[],'LAN routing':[]}
        logging.info("Fetching flow details")
        flows=[]
        sp_l=[]
        details = {}
        for para in flow_para:
            r=self.verifyFlowsCount(**para)
            if r == False:
                logging.info("Failed to get flow details for requested parameter: {}".format(para))
            else:
                flows+=self.flows
                sp_l+=[para['sp'] for x in self.flows]
        logging.info('Total flows found for given parameter: {}'.format(len(flows)))
        if len(flows) == 0:
            return False
        r={}
        for x in list(expected_routing.keys()):
            r[x]={}
            for a in  expected_routing[x]: 
                r[x][a]=0
        for s,f in zip(sp_l,flows):
            raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (f[0], f[1]), sp=s)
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
            logging.info('debug3 {}'.format(details))
            for x in list(expected_routing.keys()):
                if len(expected_routing[x]) == 0:
                    continue
                for a in  expected_routing[x]: 
                    if x == 'WAN routing':
                        if re.search(a,details['General']['Route']['WAN routing']):
                            r[x][a]+=1
                    elif x == 'LAN routing':
                        if re.search(a,details['General']['Route']['LAN routing']):
                            r[x][a]+=1
                    else:
                        logging.info('{} is not expected one'.format(x))
        logging.info('Flow routing information:{}'.format(r))
        return r

    def iperf_traffic(self,src,dst,port=5001,dst_ip=None,client_para=None,server_para=None,clear_process=[]):
        self.clear_buffer(dst['tgsess'],src['tgsess'])
        if clear_process:
            self.step.genStep("killall iperf")
            [x['tgsess'].execute('killall iperf') for x in clear_process]
            self.step.genStep("remove iperf_out* files")
            [x['tgsess'].execute('rm -f iperf_out*') for x in clear_process]
        if dst_ip == None:
           dst_ip=dst['datapath_ip']
        client_cmd= 'iperf -c {} -p {}'.format(dst_ip,port)
        if client_para != None:
            client_cmd= client_cmd+' '+' '.join(client_para)
        server_cmd='iperf -s -p {}'.format(port)
        if server_para != None:
            server_cmd= server_cmd+' '+' '.join(server_para)
        t=int(time.time())
        r=['iperf_out_client_'+str(t), 'iperf_out_server_'+str(t)]
        client_cmd='nohup '+client_cmd+' > {} 2>&1 &'.format(r[0])
        server_cmd='nohup '+server_cmd+' > {} 2>&1 &'.format(r[1])
        logging.info('Server command to be executed {}'.format(server_cmd))
        logging.info('Client command to be executed {}'.format(client_cmd))
        dst['tgsess'].execute(server_cmd)
        src['tgsess'].execute(client_cmd)
        return r

    def validate_iperf_traffic(self,src,dst,file_name,dst_ip=None,port=5001):
        if dst_ip == None:
           dst_ip=dst['datapath_ip']
        src_ip=src['datapath_ip']
        dst['tgsess'].sendline('')
        self.clear_buffer(dst['tgsess'],src['tgsess'])
        c=src['tgsess'].execute('cat {}'.format(file_name[0]))
        d=dst['tgsess'].execute('cat {}'.format(file_name[1]))
        logging.info("client iperf log:{}\n\n\nserver iperf log:{}".format(c,d))
        if not re.search('local {} port[0-9 ]+connected with {} port {}'.format(src_ip,dst_ip,port),c):
            self.step.genStep("The client failed to connect server")
            return False
        self.step.genStep("Client:{} established connection with server:{} successully".format(src_ip,dst_ip))
        return True

    def clear_buffer(self,*child):
        for s in child:
            try:
                s.sendline('')
                s.sendline('')
                time.sleep(4)
                s.read_nonblocking(1000000,2)
            except pexpect.TIMEOUT:
                pass
            finally:
                s.prompt(1)

    def getOspfNeighborsState(self, sp, neighbors=[]):
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_NEIGHBOR_STATE % '0', sp)
        neighbors_state = []
        if rest_data:
            self.step.genInfo('Get the neighbors "%s" state on the default segment on the appliance %s.' % (neighbors, sp['name']))
            peers = [x for x in rest_data['neighborState'] if x['ip_addr'] in neighbors]
            neighbors_state = [x['neighbor_state'] for x in peers]
        return neighbors_state

    def verify_rtm_rib(self, sp, prefixes, nexthop=None):
        output = sp.execute("show rtm rib")
        for prefix in prefixes:
            flag = False
            for line in output.split("\n"):
                if prefix in line and nexthop in line:
                    flag = True
                    break
            assert_true(flag, "%s route with nexthop %s not found in 'sh rtm rib' output" % (prefix, nexthop))

    def verify_route_adverised_to_neighbor(self, sp, neighbor_ip, prefixes):
        cmd =  'show bgp segment 0 neighbor %s advertised-routes' % neighbor_ip
        output = sp.execute(cmd)
        for prefix in prefixes:
            flag = False
            for line in output.split("\n"):
                if prefix in line:
                    flag = True
                    break
            assert_true(flag, "%s route not advertised to neighbor %s" % (prefix, neighbor_ip))

    def tearDown(self):
        self.step.genStep('Restore settings.')
        self.after()

    def Configure_Loop_Detection(self, appliance, **data):
        default_data = {"adv_loop_max_updates": 10, "adv_loop_interval": "900"}
        if data != {}:
            default_data.update(data)
        cfg = appliancePostBySp(RestURL.BGP_CONFIG_GLOBAL, default_data, appliance)
        self.step.genStep("{}".format(cfg))
        return True
