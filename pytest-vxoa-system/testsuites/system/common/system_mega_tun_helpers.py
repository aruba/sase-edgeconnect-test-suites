from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import lab_credentials
import pdb

def addSubInterfaces(sps, subInts, mode=1):
    # use GET /deployment to find out deployment mode: router, inroute or bridge
    restData = applianceGetBySp(RestURL.DEPLOYMENT, sps)
    depMode = restData["sysConfig"]["mode"] #: "bridge",
    maxBw  = restData['scalars']['defaultMaxWanBandwidth']        
    ifs = len(restData['modeIfs'])  # the number of wan interfaces
    if depMode == 'bridge':  # 'Yes' if fruit == 'Apple' else 'No'
        maxInts = 20/ifs
        #numInts = [maxInts,subInts][subInts]
        if subInts > 0: numInts=subInts
        else: numInts = maxInts
        for ifInt in restData['modeIfs']:
            rName = ifInt['ifName']
            baseIp = ifInt['applianceIPs'][0]['ip']
            nextHop  = ifInt['applianceIPs'][0]['wanNexthop']                
            netMask = ifInt['applianceIPs'][0]['mask']
            addSubIfaceBridgeModeCli(sps, numInts, maxBw, mode)
            
    elif depMode == 'router':
        maxInts = 20/ifs  # old school router
        if restData["sysConfig"]["inline"]:
            maxInts = 20/(ifs/2)
        if subInts > 0: numInts = subInts  
        else: numInts = maxInts
        addSubIfaceRouteModeCli(sps, numInts, restData, 'wan', maxBw, mode=mode)    # wan or lan
        addSubIfaceRouteModeCli(sps, numInts, restData, 'lan', maxBw, mode=mode)    # wan or lan
    else: # serverer
        print('Server mode nor suported yet')

def addSubIfaceRouteModeCli(sps, numSubs, dep, subType, maxBw, vLan=0, mode=1):
    # adds sub interfaces to all subType interfaces, wan0, wan1 or lan0, lan1 ...
    # system router %s ip %s /24 nexthop %s" % (def_router, int_ip, nh))
    # system router %s ip %s outbound-max-bw 20000
    sp = ApplianceSession(sps)
    iCnt = 0
    while iCnt < len(dep['modeIfs']):    
        # find the router ifName
        if subType in dep['modeIfs'][iCnt]['ifName']:
            ifName = dep['modeIfs'][iCnt]['ifName']  # wan0
            devNum = dep['modeIfs'][iCnt]['devNum']  # rtr1
        else:
            iCnt += 1
            continue                
        ipAddr = dep['modeIfs'][iCnt]['applianceIPs'][0]['ip']
        gw = dep['modeIfs'][iCnt]['applianceIPs'][0]['wanNexthop']
        mask = dep['modeIfs'][iCnt]['applianceIPs'][0]['mask']
        
        cnt = 1
        while cnt <= numSubs:
            ss = cnt + int(ipAddr.rsplit(".",1)[1])
            subIp = ipAddr.rsplit(".",1)[0] + ".%s" % ss
            if mode:
                cliCmd1 = "system router %s ip %s /24 nexthop %s vlan %s" % (devNum, subIp, gw, vLan)
                cliCmd2 = "system router %s ip %s  outbound-max-bw %s" % (devNum, subIp, maxBw)
                #cliCmd3 = "system router %s ip %s  inbound-max-bw %s" % (devNum, subIp, maxBw)
            else:
                cliCmd1 = "no system router %s" % devNum
                cliCmd2 = ""
            sp.execute(cliCmd1)
            sp.execute(cliCmd2)
            cnt += 1
        iCnt += 1
        if not mode: # recreate the native interface
            sp.execute("system router %s create interface %s wan" % (devNum, ifName))
            sp.execute("system router %s ip %s /24 nexthop %s vlan %s" % (devNum, ipAddr, gw, vLan))
            sp.execute("system router %s ip %s  outbound-max-bw %s" % (devNum, ipAddr, maxBw))
        logger.info("Created %s sub interfaces for %s" % (numSubs, devNum))
    sp.close()

    
def addSubIfaceBridgeModeCli(sps, numSubs, maxBw, mode=1):
    # "interface bvi0:1 ip address <redacted-ip> /24 nexthop <redacted-ip>"
    # "interface bvi0:1 outbound-max-bw 20000"
    sIp = applianceGetBySp(RestURL.INTERFACES, sps)
    sip = sIp[9]['allIPs']
    sp = ApplianceSession(sps)
    for key, value in sip.items(): #key is ifname, value has ipAdr and netmask
        ifName = key
        ipAddr = value['ip']
        netMask = value['mask']
        gw = ipAddr.rsplit('.',1)[0] + '.1'
        cnt = 1
        while cnt <= numSubs:
            ss = cnt + int(ipAddr.rsplit(".",1)[1])
            subIp = ipAddr.rsplit(".",1)[0] + ".%s" % ss
            if mode:
                cliCmd1 = "interface %s:%s ip address %s /%s nexthop %s" % (ifName, cnt, subIp, netMask, gw)
                cliCmd2 = "interface %s:%s outbound-max-bw %s" % (ifName, cnt, maxBw)
            else:
                cliCmd1 = "no interface %s:%s" % (ifName, cnt)
                cliCmd2 = ""
            sp.execute(cliCmd1)
            sp.execute(cliCmd2)
            cnt += 1
        logger.info("Created %s sub interfaces" % numSubs)
    sp.close()

    
def deleteMultiSpsRoutePoliciesByRest(sps):
    mapName = 'map1'
    url = RestURL.ROUTE_MAPS
    restData = applianceGetBySp(url, sps)
    url = RestURL.ROUTE_MAP_DELETE
    # {"map1": {"<priority1>": "","<priority2>": ""}}
    dData = {}
    dData['map1'] = dict()
    for key, val in restData['data']['map1']['prio'].items():
        if key != '65535':
            dData['map1'].update({key: ""})
    appliancePostBySp(url, dData, sps) 


def setMultiSpsRoutePoliciesByRest(sps, node, usePeer = 0, spSwVer = 81):
    # Create a route policy rule for each tunnel
    # Works for any number of appliances, bridge or ILRM
    mapName = 'map1'
    sourceIp = (lab_credentials.get('ip_0012') + '/24')
    destIp = (lab_credentials.get('ip_0036') + '/24')
    tunnel = 'foo'
    dData = {}
    mData = {}
    pData = {}
    dData['data'] = dict()
    mData[mapName] = dict()
    pData["prio"] = dict()
    pri = 10
    sIp1 = applianceGetBySp(RestURL.NETWORK_INTERFACES, sps[node])
    sip1 = {}
    for ifInfo in sIp1['ifInfo']: 
        if 'bvi' in ifInfo['ifname'] and ifInfo['oper'] and sIp1['sysConfig']['mode'] == 'bridge':
            sip = {ifInfo['ifname']:{'ip':ifInfo['ipv4'], 'mask':ifInfo['ipv4mask']}}
            sip1.update(sip)                
        elif 'wan' in ifInfo['ifname'] and ifInfo['oper'] and sIp1['sysConfig']['mode'] == 'router':
            sip = {ifInfo['ifname']:{'ip':ifInfo['ipv4'], 'mask':ifInfo['ipv4mask']}}
            sip1.update(sip)                
    if usePeer:
        logger.info("~~~~~~~~~~~ Route maps using peers")
    else:
        logger.info("~~~~~~~~~~~ Route maps using tunnels")

    cnt = 0 # used to ref appliances tunnels
    sCnt = 0    # used to ref 1st appliance DP ips
    while sCnt < len(sps):
        if sps[sCnt]['name'] == sps[node]['name']:
            sCnt+= 1
            continue   # don't create RP to itself
            
        sip2 = {}
        sIp2 = applianceGetBySp(RestURL.NETWORK_INTERFACES, sps[sCnt])
        for ifInfo in sIp2['ifInfo']: 
            if 'bvi' in ifInfo['ifname'] and ifInfo['oper'] and sIp2['sysConfig']['mode'] == 'bridge':
                sip = {ifInfo['ifname']:{'ip':ifInfo['ipv4'], 'mask':ifInfo['ipv4mask']}}
                sip2.update(sip)                
            elif 'wan' in ifInfo['ifname'] and ifInfo['oper'] and sIp2['sysConfig']['mode'] == 'router':
                sip = {ifInfo['ifname']:{'ip':ifInfo['ipv4'], 'mask':ifInfo['ipv4mask']}}
                sip2.update(sip) 
        uCnt = 0                    
        for key1, val1 in sip1.items():
            sourceIp = val1['ip']
            srcNet = sourceIp + '/32'  # 8.1
            if spSwVer == 80:
                srcNet = sourceIp.rsplit(".",1)[0] + '.0'      # 8.0  Note this will mess you up
            #srcNet = sourceIp.rsplit(".",1)[0] + '.0/24'  # 8.1
            tCnt = 0   # Used to ref 1st appliance
            for key2, val2 in sip2.items(): 
                destIp = val2['ip']
                dstNet = destIp + '/32'
                if spSwVer == 80:
                    dstNet = destIp.rsplit(".",1)[0] + '.0'
                if usePeer:
                    tunnel = "to_%s%s_%s_%s" % ('foo',uCnt,uCnt,tCnt)
                    dstNet = "%s.%s.%s.0/24" % (sCnt,uCnt+sCnt,tCnt)
                    pData['prio'] = routeMapRulesRestMapBuilderPeer(mapName, pri, srcNet, dstNet, tunnel, pData['prio'])
                else:
                    tunnel = "to_%s_%s_%s" % (sps[sCnt]['name'],uCnt,tCnt)
                    if spSwVer == 80:
                        pData['prio'] = routeMapRulesRestMapBuilder80(mapName, pri, srcNet, dstNet, tunnel, pData['prio']) # 8.1
                    else:
                        pData['prio'] = routeMapRulesRestMapBuilder(mapName, pri, srcNet, dstNet, tunnel, pData['prio']) # 8.0
                pri += 1
                tCnt += 1
            uCnt += 1                    
        sCnt+= 1
        cnt += 1
    # add the last options
    mData[mapName] = pData
    dData['data'] = mData
    if spSwVer == 80:
        dData = routeMapRulesRestMapBuilder80(mapName, pri, sourceIp, destIp, tunnel, dData, 1)
    else:
        dData = routeMapRulesRestMapBuilder(mapName, pri, sourceIp, destIp, tunnel, dData, 1)
    url = RestURL.ROUTE_MAPS
    appliancePostBySp(url, dData, sps[node]) 

def routeMapRulesRestMapBuilder80(mapName, pri, sourceNet, destNet, tunnel, dataDic, mask=('255.255.255.0'), getOpts=0):
    if getOpts:
        dataDic["options"] = {"activeMap": mapName}
    else:
        dataDic[pri] = {
        "set": {"0": {"auto_mod": "default", "peer": "", "auto_overlay": 0, "self": 0, 
          "auto_ena": False, "drop_ena": False, "auto_prefif": "none", "down_action": "pass-through", 
          "passthru_ena": False, "passthru_shape_ena": True, "tun_pri": "to_ecv-b_1_2"}}, 
        "match": {"0": {"dest": {"addr": {"ipv4": {"static": {"mask_len": mask,"ipaddr": destNet}}, 
          "ipv6": {"static": { "ipv6prefix": "::/0"}}}, 
          "port": 0},"self": 0,"dscp": "any","protocol": "ip","ipver": "ipv4", "acl": "", "application": "any", 
          "source": {"addr": {"ipv4": {"static": {"mask_len": mask,"ipaddr": sourceNet}}, 
          "ipv6": {"static": {"ipv6prefix": "::/0"}}}}, "src": {"port": 0}, "vlan": "any"}}, 
          "self": pri, "comment": "", "gms_marked": False}
    return dataDic

    
def routeMapRulesRestMapBuilder(mapName, pri, sourceNet, destNet, tunnel, dataDic, getOpts=0):
    if getOpts:
        dataDic["options"] = {"merge": False,"activeMap": mapName}
    else:
        dataDic[pri] = {
        "set": {"0": {"auto_mod": "default","peer": "", "self": 0,
          "auto_ena": False,"drop_ena": False,"auto_prefif": "none","down_action": "pass-through",
          "passthru_ena": False, "passthru_shape_ena": True,"tun_pri": tunnel}},
        "match": {"0": {"self": 0, "src_ip": sourceNet, "dst_ip": destNet}}}
        #dataDic["self"] = mapName
    return dataDic


def routeMapRulesRestMapBuilderPeer(mapName, pri, sourceNet, destNet, tunnel, dataDic, getOpts=0):
    if getOpts:
        dataDic["options"] = {"merge": False,"activeMap": mapName, "templateApply": False}
    else:
        dataDic[pri] = {
        "set": {"0": {"auto_mod": "balance","peer": tunnel, "auto_overlay": 0, "self": 0,
          "auto_ena": False,"drop_ena": False,"auto_prefif": "none","down_action": "pass-through",
          "passthru_ena": False, "passthru_shape_ena": True,"tun_pri": ""}},
        "match": {"0": {"self": 0, "acl": "", "src_ip": sourceNet, "dst_ip": destNet, "vlan": "any.any"}},
        "self": pri,
        "comment": "",
        "gms_marked": False}
    return dataDic

def setFullMeshTunnelsToMultipleSpsByRest(sps, node):
    sIp1 = applianceGetBySp(RestURL.NETWORK_INTERFACES, sps[node])
    sip1 = {}
    for ifInfo in sIp1['ifInfo']: 
        if 'bvi' in ifInfo['ifname'] and ifInfo['oper'] and sIp1['sysConfig']['mode'] == 'bridge':
            sip = {ifInfo['ifname']:{'ip':ifInfo['ipv4'], 'mask':ifInfo['ipv4mask']}}
            sip1.update(sip)                
        elif 'wan' in ifInfo['ifname'] and ifInfo['oper'] and sIp1['sysConfig']['mode'] == 'router':
            sip = {ifInfo['ifname']:{'ip':ifInfo['ipv4'], 'mask':ifInfo['ipv4mask']}}
            sip1.update(sip)                
    data = {}
    cnt = 0
    sCnt = 0   # Used to ref remote appliance
    while sCnt < len(sps):
        if sps[sCnt]['name'] == sps[node]['name']:
            sCnt+= 1
            continue   # don't create tunnels to itself
        sip2 = {}
        sIp2 = applianceGetBySp(RestURL.NETWORK_INTERFACES, sps[sCnt])
        for ifInfo in sIp2['ifInfo']: 
            if 'bvi' in ifInfo['ifname'] and ifInfo['oper'] and sIp2['sysConfig']['mode'] == 'bridge':
                sip = {ifInfo['ifname']:{'ip':ifInfo['ipv4'], 'mask':ifInfo['ipv4mask']}}
                sip2.update(sip)                
            elif 'wan' in ifInfo['ifname'] and ifInfo['oper'] and sIp2['sysConfig']['mode'] == 'router':  #ifInfo['wan-if']
                sip = {ifInfo['ifname']:{'ip':ifInfo['ipv4'], 'mask':ifInfo['ipv4mask']}}
                sip2.update(sip)
        uCnt = 0                    
        for key1, val1 in sip1.items():
            sourceIp = val1['ip']
            tCnt = 0    # used to ref 2nd appliance DP ips
            for key2, val2 in sip2.items(): 
                destIp = val2['ip']
                tunName = "to_%s_%s_%s" % (sps[sCnt]['name'],uCnt,tCnt)
                data = tunnelRestMapBuilder(tunName, sourceIp, destIp, data)
                tCnt += 1
            uCnt += 1
        sCnt+= 1
        cnt += 1
    # create all single ended tunnels
    url = RestURL.TUNNELS
    # write data to file
    if 0:
        fName = 'restMap-%s.txt' % sps[node]['name'] 
        dFile = open(fName, "w+")
        dFile.write("{0}".format(data))
        dFile.close()
    
    logger.info("Build Tunnels by Rest: %s" % sps[node]['name'])
    appliancePostBySp(url, data, sps[node]) 
    logger.info("Done building tunnels: %s" % sps[node]['name'])

    
def getInterfaceIp(sps, iFace, mode='ipsec'):
    sIp1 = applianceGetBySp(RestURL.NETWORK_INTERFACES, sps)
    sip1 = {}
    for ifInfo in sIp1['ifInfo']: 
        if 'bvi' in ifInfo['ifname'] and ifInfo['oper'] and sIp1['sysConfig']['mode'] == 'bridge':
            sip = {ifInfo['ifname']:{'ip':ifInfo['ipv4'], 'mask':ifInfo['ipv4mask']}}
            sip1.update(sip)                
        elif iFace in ifInfo['ifname'] and ifInfo['oper'] and sIp1['sysConfig']['mode'] == 'router': # 'wan'
            sip = {ifInfo['ifname']:{'ip':ifInfo['ipv4'], 'mask':ifInfo['ipv4mask']}}
            sip1.update(sip)
    return sip1            
    
   
# create tunnels between
def setTunnelsToMultipleSpsByRest(sps, node, mode='ipsec', iFace1='wan0', iFace2='wan0'):
    tunData = {}
    sIp1 = applianceGetBySp(RestURL.NETWORK_INTERFACES, sps[node])
    sip1 = {}
    for ifInfo in sIp1['ifInfo']: 
        if ('bvi' in ifInfo['ifname']) and ifInfo['oper'] and (sIp1['sysConfig']['mode'] == 'bridge'):
            sip1[ifInfo['ifname']] = {'ip':ifInfo['ipv4'], 'mask':ifInfo['ipv4mask']}
            #sip = {ifInfo['ifname']:{'ip':ifInfo['ipv4'], 'mask':ifInfo['ipv4mask']}}
            #sip1.update(sip)                
        elif ('wan' in ifInfo['ifname']) and ifInfo['oper'] and (sIp1['sysConfig']['mode'] == 'router'):
            sip1[ifInfo['ifname']] = {'ip':ifInfo['ipv4'], 'mask':ifInfo['ipv4mask']}
            #sip = {ifInfo['ifname']:{'ip':ifInfo['ipv4'], 'mask':ifInfo['ipv4mask']}}
            #sip1.update(sip) 
    logger.info("sIp1: %s." % sIp1)
    logger.info("sip1: %s." % sip1)
    data = {}
    cnt = 0
    sCnt = 0   # Used to ref remote appliance
    while sCnt < len(sps):
        if sps[sCnt]['name'] == sps[node]['name']:
            sCnt+= 1
            continue   # don't create tunnels to itself
        sip2 = {}
        sIp2 = applianceGetBySp(RestURL.NETWORK_INTERFACES, sps[sCnt])
        for ifInfo in sIp2['ifInfo']: 
            if ('bvi' in ifInfo['ifname']) and ifInfo['oper'] and (sIp2['sysConfig']['mode'] == 'bridge'):
                sip2[ifInfo['ifname']] = {'ip':ifInfo['ipv4'], 'mask':ifInfo['ipv4mask']}
                #sip = {ifInfo['ifname']:{'ip':ifInfo['ipv4'], 'mask':ifInfo['ipv4mask']}}
                #sip2.update(sip)                
            elif ('wan' in ifInfo['ifname']) and ifInfo['oper'] and (sIp2['sysConfig']['mode'] == 'router'):  #ifInfo['wan-if']
                sip2[ifInfo['ifname']] = {'ip':ifInfo['ipv4'], 'mask':ifInfo['ipv4mask']}
                #sip = {ifInfo['ifname']:{'ip':ifInfo['ipv4'], 'mask':ifInfo['ipv4mask']}}
                #sip2.update(sip)
        uCnt = 0
        logger.info("sIp2: %s." % sIp2)
        logger.info("sip2: %s." % sip2)
        for key1, val1 in sip1.items():
            sourceIp = val1['ip']
            ipList = []
            ipList.append(sourceIp)
            tCnt = 0    # used to ref 2nd appliance DP ips
            #pdb.set_trace()
            logger.info(sourceIp)
            if sourceIp != '':
                for key2, val2 in sip2.items():
                    if key1[-1] != key2[-1]:
                        continue  # no full mesh tunnels
                    destIp = val2['ip']
                    logger.info(destIp)
                    if destIp != '':
                        tunName = "to_%s_%s_%s" % (sps[sCnt]['name'],uCnt,tCnt)
                        data = tunnelRestMapBuilder(tunName, sourceIp, destIp, data, mode)
                        ipList.append(destIp)
                        tunData[tunName] = ipList
                        tCnt += 1
            uCnt += 1
        sCnt+= 1
        cnt += 1
    # create all single ended tunnels
    url = RestURL.TUNNELS
    # write data to file
    if 0:
        fName = 'restMap-%s.txt' % sps[node]['name'] 
        dFile = open(fName, "w+")
        dFile.write("{0}".format(data))
        dFile.close()
    
    logger.info("Build Tunnels by Rest: %s" % sps[node]['name'])
    logger.info("Tunnels data: %s" % data)
    appliancePostBySp(url, data, sps[node])
    logger.info("Done building tunnels: %s, data: %s." % (sps[node]['name'], tunData))
    return tunData


def setTunnelsToMultipleSpsByRestCli(sps, node, mode='udp', iFace1='wan0', iFace2='wan0', publicIpInt=None, uCnt=0, tCnt=0):
    # this was added because setTunnelsToMultipleSpsByRest can only add 1 tunnel per appliance, need to modify for 4port sys mode 
    tunData = {}
    tunName = ''
    destIp = ''
    sIp1 = applianceGetBySp(RestURL.NETWORK_INTERFACES, sps[node])
    sip1 = {}
    for ifInfo in sIp1['ifInfo']: 
        if ifInfo['ifname'] == iFace1:
            sip1[ifInfo['ifname']] = {'ip':ifInfo['ipv4'], 'mask':ifInfo['ipv4mask']}
    logger.info("sIp1: %s." % sIp1)
    logger.info("sip1: %s." % sip1)
    data = {}
    cnt = 0
    sCnt = 0   # Used to ref remote appliance
    while sCnt < len(sps):
        if sps[sCnt]['name'] == sps[node]['name']:
            sCnt+= 1
            continue   # don't create tunnels to itself
        sip2 = {}
        sIp2 = applianceGetBySp(RestURL.NETWORK_INTERFACES, sps[sCnt])
        for ifInfo in sIp2['ifInfo']:  # bridge mode public ip is in the wanx dic element not bvix
            if publicIpInt and ifInfo['ifname'] == publicIpInt: # wan%s' % iFace2[-1]: 
                sip2[ifInfo['ifname']] = {'ip':ifInfo['publicIp'], 'mask':ifInfo['ipv4mask']}
                break
            elif ifInfo['ifname'] == iFace2 and ifInfo['oper']:
                sip2[ifInfo['ifname']] = {'ip':ifInfo['ipv4'], 'mask':ifInfo['ipv4mask']}
        #uCnt = 0
        logger.info("sIp2: %s." % sIp2)
        logger.info("sip2: %s." % sip2)
        for key1, val1 in sip1.items():
            sourceIp = val1['ip']
            ipList = []
            ipList.append(sourceIp)
            #tCnt = 0    # used to ref 2nd appliance DP ips
            #pdb.set_trace()
            logger.info(sourceIp)
            if sourceIp != '':
                for key2, val2 in sip2.items():
                    if key1[-1] != key2[-1]:
                        continue  # no full mesh tunnels
                    # Fixme, when adding 2nd tunnel the rest post is overwriting the 1st tun, use cli
                    destIp = val2['ip']
                    tunName = "to_%s_%s_%s" % (sps[sCnt]['name'],uCnt,tCnt)
                    logger.info(destIp)
                    if destIp != '':
                        data = tunnelRestMapBuilder(tunName, sourceIp, destIp, data, mode)
                        #data = tunnelRestMapBuilder82(tunName, sourceIp, destIp, data, mode)
                        ipList.append(destIp)
                        tunData[tunName] = ipList
                        tCnt += 1
                        break
            uCnt += 1
        sCnt+= 1
        cnt += 1
    # create all single ended tunnels
    #url = RestURL.TUNNELS
    url = RestURL.TUNNELS_ID
    # write data to file
    if 0:
        fName = 'restMap-%s.txt' % sps[node]['name'] 
        dFile = open(fName, "w+")
        dFile.write("{0}".format(data))
        dFile.close()
    
        logger.info("Build Tunnels by Rest: %s" % sps[node]['name'])
        appliancePostBySp(url % tunName, data, sps[node]) 
    logger.info("Build Tunnels by CLI: %s" % sps[node]['name'])
    tunnelCliCommand(sps[node]['sess'],tunName, sourceIp, destIp, mode)

    logger.info("Done building tunnels: %s, data: %s." % (sps[node]['name'], tunData))
    return tunData

    
def tunnelCliCommand(sess, tunName, sourceIp, destIp, mode='udp'):       
    sess.execute("interface tunnel %s create %s %s 32 auto udp" % (tunName, sourceIp, destIp))
    if mode != 'udp':
        sess.execute("interface tunnel %s %s enable" % (tunName, mode))
    sess.execute("interface tunnel %s admin up" % tunName)
    #interface tunnel to_ECVB_0_2 ipsec enable
    
    
def tunnelRestMapBuilder(tunName, sourceIp, destIp, data, mode='ipsec'):
    if mode == "ipsec":
        data[tunName] = {"alias":tunName,"mode":mode,"source":sourceIp,"local_vrf":0,"destination":destIp,
                         "ipsec_suite_b":"none", "admin":"up",
                         "pkt":{"fec_enable_str":"disable","reorder_wait":100,"fec_reset_intvl":10,"fec_max_ratio":10,
                                "fec_min_ratio":0},
                         "threshold":{"retry_count":30,"fastfail":0,"latency":0,"loss":0,"jitter":0,
                                      "fastfail-wait-base":150,"fastfail-wait-rtt":2},
                         "ctrl_pkt":{"dscp":"be"},"auto_mtu":True,"max_bw_auto":True,"min_bw":100,"udp_dest_port":4163,
                         "udp_flows":256,"ipsec_enable":True,
                         "ipsec":{"security":{"ah":{"algorithm":"sha1"},"esp":{"algorithm":""}},
                                  "ipsec_suite_b":"none","lifetime":360,"lifebytes":0,"pfs":True,"pfsgroup":"14",
                                  "ike_aalg":"sha1","ike_ealg":"default","ike_version":2,"ike_prf":"auto",
                                  "dhgroup":"14","ike_lifetime":360,"dpd_delay":10,"dpd_retry":3,"id_type":"address",
                                  "id_str":"","exchange_mode":"aggressive","ike_id_local":"","ike_id_remote":""},
                         "ipsec_arc_window":"8192","presharedkey":lab_credentials.get('ipsec_psk')}
    else:
        data[tunName] = {"admin": "up","max_bw": 20000,"ctrl_pkt": {"dscp": "be"},
          "self": tunName,"udp_flows": 256,"source": sourceIp,"gms_marked": False,"id2": 0,
          "min_bw": 32,"alias": tunName,"destination": destIp,"udp_dest_port": 4163,
          "pkt": {"frag_enable": True,"fec_enable_str": "disable","coalesce_enable": True,
            "fec_reset_intvl": 10,"coalesce_wait": 0,"reorder_wait": 100},
          "auto_mtu": True,
          "threshold": {"dbw_aimd": False,"fastfail-wait-rtt": 2,"retry_count": 30,"latency": 0,
            "fastfail": 0,"dbw_rserc": False,"fastfail-wait-base": 150,"jitter": 0,"loss": 0},
          "gre_proto": 2048,"ipsec_enable": False,"mode": mode,"mtu": 1500,"ipsec_arc_window": "1024",
          "tag_name": "","max_bw_auto": True,"options": 0}

    return data    

def tunnelRestMapBuilder82(tunName, sourceIp, destIp, data, mode='ipsec'):       
    data[tunName] = {"min_bw": 32,"max_bw_auto": True,"max_bw": 20000,"admin": "up","ipsec_arc_window": "1024",
      "mode": mode, "ctrl_pkt": {"dscp": "be"}, "destination": destIp, "pkt": {"frag_enable": False, "fec_enable_str": "", 
      "fec_reset_intvl": 0, "fec_min_ratio": 0, "fec_max_ratio": 0, "coalesce_enable": True, "coalesce_wait": 0,"reorder_wait": 100},
      "auto_mtu": True, "threshold": {"dbw_aimd": False,"dbw_rserc": False,"retry_count": 30,"fastfail": 0},"gre_proto": 2048,
      "udp_dest_port": 4163,"source": sourceIp,"ipsec_enable": False,"mtu": 1500,"options": 0,"type": "","udp_flows": 256,
      "ipsec": {"security": {"ah": {"algorithm": ""},"esp": {"algorithm": ""}},"lifetime": 0,"lifebytes": 0,"pfsgroup": "","pfs": False,
      "ike_aalg": "","ike_ealg": "","dhgroup": "","dpd_delay": 0, "dpd_retry": 0,"id_type": "","id_str": "","exchange_mode": ""}}
      