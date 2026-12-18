#import <Foundation/Foundation.h>
#import <Photos/Photos.h>
#import <CoreLocation/CoreLocation.h>
#import <AppKit/AppKit.h>
#import <ImageIO/ImageIO.h>
#import <UniformTypeIdentifiers/UniformTypeIdentifiers.h>

static void printJSON(NSDictionary *dict) {
    NSError *err = nil;
    NSData *data = [NSJSONSerialization dataWithJSONObject:dict options:0 error:&err];
    if (data) {
        fwrite(data.bytes, 1, data.length, stdout);
        fputc('\n', stdout);
        fflush(stdout);
    } else {
        printf("{\"ok\":false,\"error\":\"JSON serialization failed\"}\n");
        fflush(stdout);
    }
}

static NSDictionary *readStdinJSON(void) {
    NSData *data = [[NSFileHandle fileHandleWithStandardInput] readDataToEndOfFile];
    if (!data || data.length == 0) return nil;
    NSError *err = nil;
    id obj = [NSJSONSerialization JSONObjectWithData:data options:0 error:&err];
    if ([obj isKindOfClass:[NSDictionary class]]) {
        return (NSDictionary *)obj;
    }
    return nil;
}

static NSString *authStatusString(PHAuthorizationStatus st) {
    switch (st) {
        case PHAuthorizationStatusAuthorized: return @"authorized";
        case PHAuthorizationStatusLimited: return @"limited";
        case PHAuthorizationStatusDenied: return @"denied";
        case PHAuthorizationStatusRestricted: return @"restricted";
        case PHAuthorizationStatusNotDetermined: return @"not_determined";
        default: return @"unknown";
    }
}

static PHAuthorizationStatus ensureAuthorized(BOOL allowPrompt) {
    PHAuthorizationStatus st = [PHPhotoLibrary authorizationStatusForAccessLevel:PHAccessLevelReadWrite];
    if (st == PHAuthorizationStatusAuthorized || st == PHAuthorizationStatusLimited) {
        return st;
    }
    if (!allowPrompt || st != PHAuthorizationStatusNotDetermined) {
        return st;
    }
    dispatch_semaphore_t sem = dispatch_semaphore_create(0);
    __block PHAuthorizationStatus result = st;
    [PHPhotoLibrary requestAuthorizationForAccessLevel:PHAccessLevelReadWrite handler:^(PHAuthorizationStatus status) {
        result = status;
        dispatch_semaphore_signal(sem);
    }];
    dispatch_semaphore_wait(sem, DISPATCH_TIME_FOREVER);
    return result;
}

static int cmdStatus(BOOL allowPrompt) {
    PHAuthorizationStatus st = ensureAuthorized(allowPrompt);
    printJSON(@{
        @"ok": @YES,
        @"status": authStatusString(st)
    });
    return 0;
}

static int cmdScan(NSString *outPath) {
    PHAuthorizationStatus st = ensureAuthorized(YES);
    if (st != PHAuthorizationStatusAuthorized && st != PHAuthorizationStatusLimited) {
        printJSON(@{
            @"ok": @NO,
            @"status": authStatusString(st),
            @"error": @"Kein Zugriff auf die Apple Fotos-Mediathek. Bitte unter Systemeinstellungen -> Datenschutz & Sicherheit -> Fotos freigeben."
        });
        return 1;
    }

    // 1. User-Alben einlesen und Zuordnung Asset -> Album-IDs aufbauen
    NSMutableArray *albumsList = [NSMutableArray array];
    NSMutableDictionary<NSString *, NSMutableArray<NSString *> *> *assetToAlbums = [NSMutableDictionary dictionary];

    PHFetchResult<PHAssetCollection *> *userAlbums = [PHAssetCollection fetchAssetCollectionsWithType:PHAssetCollectionTypeAlbum
                                                                                              subtype:PHAssetCollectionSubtypeAny
                                                                                              options:nil];
    [userAlbums enumerateObjectsUsingBlock:^(PHAssetCollection *col, NSUInteger idx, BOOL *stop) {
        NSString *albId = col.localIdentifier ?: @"";
        NSString *title = col.localizedTitle ?: @"Unbenannt";
        PHFetchResult<PHAsset *> *inAlb = [PHAsset fetchAssetsInAssetCollection:col options:nil];
        NSUInteger count = inAlb.count;
        [albumsList addObject:@{
            @"id": albId,
            @"title": title,
            @"count": @(count)
        }];
        [inAlb enumerateObjectsUsingBlock:^(PHAsset *a, NSUInteger aIdx, BOOL *aStop) {
            NSString *aid = a.localIdentifier;
            if (!aid) return;
            NSMutableArray *arr = assetToAlbums[aid];
            if (!arr) {
                arr = [NSMutableArray arrayWithCapacity:2];
                assetToAlbums[aid] = arr;
            }
            [arr addObject:albId];
        }];
    }];

    // 2. Alle Assets (Fotos & Videos) laden
    PHFetchOptions *opts = [[PHFetchOptions alloc] init];
    opts.sortDescriptors = @[[NSSortDescriptor sortDescriptorWithKey:@"creationDate" ascending:NO]];
    opts.includeHiddenAssets = NO;

    PHFetchResult<PHAsset *> *allAssets = [PHAsset fetchAssetsWithOptions:opts];
    NSMutableArray *items = [NSMutableArray arrayWithCapacity:allAssets.count];

    NSDateFormatter *isoFmt = [[NSDateFormatter alloc] init];
    isoFmt.locale = [NSLocale localeWithLocaleIdentifier:@"en_US_POSIX"];
    isoFmt.dateFormat = @"yyyy-MM-dd'T'HH:mm:ss";

    [allAssets enumerateObjectsUsingBlock:^(PHAsset *asset, NSUInteger idx, BOOL *stop) {
        @autoreleasepool {
            if (asset.mediaType != PHAssetMediaTypeImage && asset.mediaType != PHAssetMediaTypeVideo) {
                return;
            }
            NSString *aid = asset.localIdentifier ?: @"";
            NSString *typeStr = (asset.mediaType == PHAssetMediaTypeVideo) ? @"video" : @"image";

            NSMutableArray *subtypes = [NSMutableArray array];
            PHAssetMediaSubtype sub = asset.mediaSubtypes;
            if (sub & PHAssetMediaSubtypePhotoScreenshot) [subtypes addObject:@"screenshot"];
            if (sub & PHAssetMediaSubtypePhotoLive) [subtypes addObject:@"live"];
            if (sub & PHAssetMediaSubtypePhotoPanorama) [subtypes addObject:@"panorama"];
            if (sub & PHAssetMediaSubtypePhotoHDR) [subtypes addObject:@"hdr"];
            if (sub & PHAssetMediaSubtypePhotoDepthEffect) [subtypes addObject:@"portrait"];
            if (sub & PHAssetMediaSubtypeVideoHighFrameRate) [subtypes addObject:@"slomo"];
            if (sub & PHAssetMediaSubtypeVideoTimelapse) [subtypes addObject:@"timelapse"];
            if (asset.representsBurst) [subtypes addObject:@"burst"];

            NSString *dateStr = @"";
            double ts = 0;
            if (asset.creationDate) {
                dateStr = [isoFmt stringFromDate:asset.creationDate] ?: @"";
                ts = [asset.creationDate timeIntervalSince1970];
            }

            // Dateiname & Größe aus PHAssetResource (funktioniert auch für iCloud-Assets)
            NSString *filename = @"";
            long long totalSize = 0;
            NSString *uti = @"";
            NSArray<PHAssetResource *> *resources = [PHAssetResource assetResourcesForAsset:asset];
            for (PHAssetResource *res in resources) {
                BOOL isPrimary = (res.type == PHAssetResourceTypePhoto ||
                                  res.type == PHAssetResourceTypeVideo ||
                                  res.type == PHAssetResourceTypeFullSizePhoto ||
                                  res.type == PHAssetResourceTypeFullSizeVideo);
                if (filename.length == 0 || isPrimary) {
                    if (res.originalFilename.length > 0 && (filename.length == 0 || res.type == PHAssetResourceTypePhoto || res.type == PHAssetResourceTypeVideo)) {
                        filename = res.originalFilename;
                        uti = res.uniformTypeIdentifier ?: @"";
                    }
                }
                @try {
                    id sz = [res valueForKey:@"fileSize"];
                    if ([sz isKindOfClass:[NSNumber class]]) {
                        long long b = [sz longLongValue];
                        if (b > 0) totalSize += b;
                    }
                } @catch (NSException *ex) {
                    // ignore
                }
            }
            if (filename.length == 0) {
                filename = (asset.mediaType == PHAssetMediaTypeVideo) ? @"Video.mov" : @"Foto.heic";
            }

            NSArray *albIds = assetToAlbums[aid] ?: @[];

            NSMutableDictionary *entry = [NSMutableDictionary dictionaryWithDictionary:@{
                @"id": aid,
                @"filename": filename,
                @"uti": uti,
                @"type": typeStr,
                @"subtypes": subtypes,
                @"date": dateStr,
                @"ts": @(ts),
                @"size": @(totalSize),
                @"w": @(asset.pixelWidth),
                @"h": @(asset.pixelHeight),
                @"dur": @(round(asset.duration * 10.0) / 10.0),
                @"fav": @(asset.favorite),
                @"albums": albIds
            }];

            if (asset.location) {
                CLLocationCoordinate2D c = asset.location.coordinate;
                if (CLLocationCoordinate2DIsValid(c) && !(c.latitude == 0.0 && c.longitude == 0.0)) {
                    entry[@"lat"] = @(round(c.latitude * 100000.0) / 100000.0);
                    entry[@"lon"] = @(round(c.longitude * 100000.0) / 100000.0);
                }
            }

            [items addObject:entry];
        }
    }];

    NSDictionary *payload = @{
        @"ok": @YES,
        @"status": authStatusString(st),
        @"count": @(items.count),
        @"albums": albumsList,
        @"items": items
    };

    if (outPath.length > 0) {
        NSError *err = nil;
        NSData *data = [NSJSONSerialization dataWithJSONObject:payload options:0 error:&err];
        if (!data || ![data writeToFile:outPath options:NSDataWritingAtomic error:&err]) {
            printJSON(@{@"ok": @NO, @"error": err ? err.localizedDescription : @"Konnte Index nicht schreiben"});
            return 1;
        }
        printJSON(@{
            @"ok": @YES,
            @"status": authStatusString(st),
            @"count": @(items.count),
            @"albums_count": @(albumsList.count),
            @"out": outPath
        });
    } else {
        printJSON(payload);
    }
    return 0;
}

static int cmdThumb(NSString *assetId, NSString *outPath, int maxPx) {
    PHAuthorizationStatus st = ensureAuthorized(NO);
    if (st != PHAuthorizationStatusAuthorized && st != PHAuthorizationStatusLimited) {
        printJSON(@{@"ok": @NO, @"error": @"Keine Fotos-Berechtigung"});
        return 1;
    }
    PHFetchResult<PHAsset *> *res = [PHAsset fetchAssetsWithLocalIdentifiers:@[assetId] options:nil];
    PHAsset *asset = res.firstObject;
    if (!asset) {
        printJSON(@{@"ok": @NO, @"error": @"Foto nicht gefunden"});
        return 1;
    }

    PHImageRequestOptions *opts = [[PHImageRequestOptions alloc] init];
    opts.synchronous = YES;
    opts.networkAccessAllowed = YES;
    opts.deliveryMode = PHImageRequestOptionsDeliveryModeHighQualityFormat;
    opts.resizeMode = PHImageRequestOptionsResizeModeFast;

    __block BOOL written = NO;
    __block NSString *errMsg = @"Vorschaubild konnte nicht geladen werden";

    CGSize targetSize = CGSizeMake(maxPx, maxPx);
    [[PHImageManager defaultManager] requestImageForAsset:asset
                                               targetSize:targetSize
                                              contentMode:PHImageContentModeAspectFill
                                                  options:opts
                                            resultHandler:^(NSImage * _Nullable image, NSDictionary * _Nullable info) {
        if (!image) {
            NSError *e = info[PHImageErrorKey];
            if (e) errMsg = e.localizedDescription;
            return;
        }
        CGImageRef cgImg = [image CGImageForProposedRect:NULL context:nil hints:nil];
        if (!cgImg) return;
        NSBitmapImageRep *rep = [[NSBitmapImageRep alloc] initWithCGImage:cgImg];
        NSData *jpg = [rep representationUsingType:NSBitmapImageFileTypeJPEG
                                        properties:@{NSImageCompressionFactor: @(0.80)}];
        if (jpg && [jpg writeToFile:outPath atomically:YES]) {
            written = YES;
        }
    }];

    if (written) {
        printJSON(@{@"ok": @YES, @"path": outPath});
        return 0;
    } else {
        printJSON(@{@"ok": @NO, @"error": errMsg});
        return 1;
    }
}

static int cmdGeocode(NSString *query) {
    CLGeocoder *geocoder = [[CLGeocoder alloc] init];
    dispatch_semaphore_t sem = dispatch_semaphore_create(0);
    __block NSArray<CLPlacemark *> *found = nil;
    __block NSError *geoErr = nil;

    [geocoder geocodeAddressString:query completionHandler:^(NSArray<CLPlacemark *> * _Nullable placemarks, NSError * _Nullable error) {
        found = placemarks;
        geoErr = error;
        dispatch_semaphore_signal(sem);
    }];

    // CoreLocation callbacks benötigen ggf. einen kurzen RunLoop-Durchlauf auf macOS CLI
    NSDate *deadline = [NSDate dateWithTimeIntervalSinceNow:12.0];
    while (dispatch_semaphore_wait(sem, DISPATCH_TIME_NOW) != 0) {
        if ([[NSDate date] compare:deadline] != NSOrderedAscending) {
            [geocoder cancelGeocode];
            printJSON(@{@"ok": @NO, @"error": @"Zeitüberschreitung bei der Ortssuche"});
            return 1;
        }
        [[NSRunLoop currentRunLoop] runMode:NSDefaultRunLoopMode beforeDate:[NSDate dateWithTimeIntervalSinceNow:0.05]];
    }

    if (geoErr || found.count == 0) {
        printJSON(@{@"ok": @NO, @"error": geoErr ? geoErr.localizedDescription : @"Ort nicht gefunden"});
        return 1;
    }

    NSMutableArray *results = [NSMutableArray array];
    for (CLPlacemark *pm in found) {
        if (!pm.location) continue;
        double radiusKm = 25.0;
        if ([pm.region isKindOfClass:[CLCircularRegion class]]) {
            CLCircularRegion *cr = (CLCircularRegion *)pm.region;
            if (cr.radius > 0) {
                radiusKm = MAX(5.0, round(cr.radius / 1000.0));
            }
        }
        NSMutableArray *parts = [NSMutableArray array];
        if (pm.name.length > 0) [parts addObject:pm.name];
        if (pm.locality.length > 0 && ![parts containsObject:pm.locality]) [parts addObject:pm.locality];
        if (pm.administrativeArea.length > 0 && ![parts containsObject:pm.administrativeArea]) [parts addObject:pm.administrativeArea];
        if (pm.country.length > 0 && ![parts containsObject:pm.country]) [parts addObject:pm.country];
        NSString *label = [parts componentsJoinedByString:@", "];
        if (label.length == 0) label = query;

        [results addObject:@{
            @"name": label,
            @"lat": @(pm.location.coordinate.latitude),
            @"lon": @(pm.location.coordinate.longitude),
            @"radius_km": @(radiusKm)
        }];
    }
    printJSON(@{@"ok": @YES, @"results": results});
    return 0;
}

static int cmdRevGeocode(double lat, double lon) {
    CLGeocoder *geocoder = [[CLGeocoder alloc] init];
    CLLocation *loc = [[CLLocation alloc] initWithLatitude:lat longitude:lon];
    dispatch_semaphore_t sem = dispatch_semaphore_create(0);
    __block NSArray<CLPlacemark *> *found = nil;
    __block NSError *geoErr = nil;

    [geocoder reverseGeocodeLocation:loc completionHandler:^(NSArray<CLPlacemark *> * _Nullable placemarks, NSError * _Nullable error) {
        found = placemarks;
        geoErr = error;
        dispatch_semaphore_signal(sem);
    }];

    NSDate *deadline = [NSDate dateWithTimeIntervalSinceNow:10.0];
    while (dispatch_semaphore_wait(sem, DISPATCH_TIME_NOW) != 0) {
        if ([[NSDate date] compare:deadline] != NSOrderedAscending) {
            [geocoder cancelGeocode];
            printJSON(@{@"ok": @NO, @"error": @"Zeitüberschreitung"});
            return 1;
        }
        [[NSRunLoop currentRunLoop] runMode:NSDefaultRunLoopMode beforeDate:[NSDate dateWithTimeIntervalSinceNow:0.05]];
    }

    CLPlacemark *pm = found.firstObject;
    if (geoErr || !pm) {
        printJSON(@{@"ok": @NO, @"error": geoErr ? geoErr.localizedDescription : @"Kein Ortsname gefunden"});
        return 1;
    }

    NSString *city = pm.locality ?: (pm.subAdministrativeArea ?: (pm.administrativeArea ?: (pm.name ?: @"")));
    NSString *country = pm.country ?: @"";
    NSString *label = city;
    if (country.length > 0) {
        label = (city.length > 0 && ![city isEqualToString:country])
            ? [NSString stringWithFormat:@"%@, %@", city, country]
            : country;
    }
    printJSON(@{
        @"ok": @YES,
        @"label": label ?: @"",
        @"city": city ?: @"",
        @"country": country ?: @""
    });
    return 0;
}

static int cmdDelete(void) {
    PHAuthorizationStatus st = ensureAuthorized(YES);
    if (st != PHAuthorizationStatusAuthorized && st != PHAuthorizationStatusLimited) {
        printJSON(@{@"ok": @NO, @"error": @"Keine Berechtigung für Fotos"});
        return 1;
    }
    NSDictionary *req = readStdinJSON();
    NSArray *ids = req[@"ids"];
    if (![ids isKindOfClass:[NSArray class]] || ids.count == 0) {
        printJSON(@{@"ok": @NO, @"error": @"Keine Foto-IDs angegeben"});
        return 1;
    }
    PHFetchResult<PHAsset *> *assets = [PHAsset fetchAssetsWithLocalIdentifiers:ids options:nil];
    if (assets.count == 0) {
        printJSON(@{@"ok": @NO, @"error": @"Keine passenden Fotos in der Mediathek gefunden"});
        return 1;
    }
    NSError *err = nil;
    BOOL ok = [[PHPhotoLibrary sharedPhotoLibrary] performChangesAndWait:^{
        [PHAssetChangeRequest deleteAssets:assets];
    } error:&err];
    if (!ok) {
        printJSON(@{
            @"ok": @NO,
            @"error": err ? err.localizedDescription : @"Löschen abgebrochen oder fehlgeschlagen"
        });
        return 1;
    }
    printJSON(@{@"ok": @YES, @"deleted": @(assets.count)});
    return 0;
}

static int cmdAlbumAdd(void) {
    PHAuthorizationStatus st = ensureAuthorized(YES);
    if (st != PHAuthorizationStatusAuthorized && st != PHAuthorizationStatusLimited) {
        printJSON(@{@"ok": @NO, @"error": @"Keine Berechtigung für Fotos"});
        return 1;
    }
    NSDictionary *req = readStdinJSON();
    NSArray *ids = req[@"ids"];
    NSString *albumId = [req[@"album_id"] isKindOfClass:[NSString class]] ? req[@"album_id"] : @"";
    NSString *newTitle = [req[@"new_album_title"] isKindOfClass:[NSString class]] ? req[@"new_album_title"] : @"";

    if (![ids isKindOfClass:[NSArray class]] || ids.count == 0) {
        printJSON(@{@"ok": @NO, @"error": @"Keine Fotos ausgewählt"});
        return 1;
    }
    PHFetchResult<PHAsset *> *assets = [PHAsset fetchAssetsWithLocalIdentifiers:ids options:nil];
    if (assets.count == 0) {
        printJSON(@{@"ok": @NO, @"error": @"Ausgewählte Fotos nicht gefunden"});
        return 1;
    }

    __block NSString *resultAlbumId = albumId;
    __block NSString *resultAlbumTitle = newTitle;
    NSError *err = nil;

    if (newTitle.length > 0) {
        BOOL ok = [[PHPhotoLibrary sharedPhotoLibrary] performChangesAndWait:^{
            PHAssetCollectionChangeRequest *createReq = [PHAssetCollectionChangeRequest creationRequestForAssetCollectionWithTitle:newTitle];
            resultAlbumId = createReq.placeholderForCreatedAssetCollection.localIdentifier;
            [createReq addAssets:assets];
        } error:&err];
        if (!ok) {
            printJSON(@{@"ok": @NO, @"error": err ? err.localizedDescription : @"Album konnte nicht angelegt werden"});
            return 1;
        }
    } else if (albumId.length > 0) {
        PHFetchResult<PHAssetCollection *> *cols = [PHAssetCollection fetchAssetCollectionsWithLocalIdentifiers:@[albumId] options:nil];
        PHAssetCollection *col = cols.firstObject;
        if (!col) {
            printJSON(@{@"ok": @NO, @"error": @"Zielalbum nicht gefunden"});
            return 1;
        }
        resultAlbumTitle = col.localizedTitle ?: @"";
        BOOL ok = [[PHPhotoLibrary sharedPhotoLibrary] performChangesAndWait:^{
            PHAssetCollectionChangeRequest *changeReq = [PHAssetCollectionChangeRequest changeRequestForAssetCollection:col];
            [changeReq addAssets:assets];
        } error:&err];
        if (!ok) {
            printJSON(@{@"ok": @NO, @"error": err ? err.localizedDescription : @"Konnte Fotos nicht zum Album hinzufügen"});
            return 1;
        }
    } else {
        printJSON(@{@"ok": @NO, @"error": @"Weder album_id noch new_album_title angegeben"});
        return 1;
    }

    printJSON(@{
        @"ok": @YES,
        @"album_id": resultAlbumId ?: @"",
        @"album_title": resultAlbumTitle ?: @"",
        @"added": @(assets.count)
    });
    return 0;
}

static int cmdFavorite(void) {
    PHAuthorizationStatus st = ensureAuthorized(YES);
    if (st != PHAuthorizationStatusAuthorized && st != PHAuthorizationStatusLimited) {
        printJSON(@{@"ok": @NO, @"error": @"Keine Berechtigung für Fotos"});
        return 1;
    }
    NSDictionary *req = readStdinJSON();
    NSArray *ids = req[@"ids"];
    BOOL val = [req[@"value"] boolValue];
    if (![ids isKindOfClass:[NSArray class]] || ids.count == 0) {
        printJSON(@{@"ok": @NO, @"error": @"Keine Fotos ausgewählt"});
        return 1;
    }
    PHFetchResult<PHAsset *> *assets = [PHAsset fetchAssetsWithLocalIdentifiers:ids options:nil];
    NSError *err = nil;
    BOOL ok = [[PHPhotoLibrary sharedPhotoLibrary] performChangesAndWait:^{
        [assets enumerateObjectsUsingBlock:^(PHAsset *a, NSUInteger idx, BOOL *stop) {
            PHAssetChangeRequest *cr = [PHAssetChangeRequest changeRequestForAsset:a];
            cr.favorite = val;
        }];
    } error:&err];
    if (!ok) {
        printJSON(@{@"ok": @NO, @"error": err ? err.localizedDescription : @"Favorit konnte nicht geändert werden"});
        return 1;
    }
    printJSON(@{@"ok": @YES, @"updated": @(assets.count), @"value": @(val)});
    return 0;
}

static int cmdSetLocation(void) {
    PHAuthorizationStatus st = ensureAuthorized(YES);
    if (st != PHAuthorizationStatusAuthorized && st != PHAuthorizationStatusLimited) {
        printJSON(@{@"ok": @NO, @"error": @"Keine Berechtigung für Fotos"});
        return 1;
    }
    NSDictionary *req = readStdinJSON();
    NSArray *ids = req[@"ids"];
    BOOL clearLoc = [req[@"clear"] boolValue];
    if (![ids isKindOfClass:[NSArray class]] || ids.count == 0) {
        printJSON(@{@"ok": @NO, @"error": @"Keine Fotos ausgewählt"});
        return 1;
    }
    CLLocation *newLoc = nil;
    if (!clearLoc) {
        if (req[@"lat"] == nil || req[@"lon"] == nil) {
            printJSON(@{@"ok": @NO, @"error": @"Koordinaten (lat/lon) fehlen"});
            return 1;
        }
        double lat = [req[@"lat"] doubleValue];
        double lon = [req[@"lon"] doubleValue];
        CLLocationCoordinate2D coord = CLLocationCoordinate2DMake(lat, lon);
        if (!CLLocationCoordinate2DIsValid(coord)) {
            printJSON(@{@"ok": @NO, @"error": @"Ungültige GPS-Koordinaten"});
            return 1;
        }
        newLoc = [[CLLocation alloc] initWithLatitude:lat longitude:lon];
    }

    PHFetchResult<PHAsset *> *assets = [PHAsset fetchAssetsWithLocalIdentifiers:ids options:nil];
    if (assets.count == 0) {
        printJSON(@{@"ok": @NO, @"error": @"Ausgewählte Fotos nicht gefunden"});
        return 1;
    }
    NSError *err = nil;
    BOOL ok = [[PHPhotoLibrary sharedPhotoLibrary] performChangesAndWait:^{
        [assets enumerateObjectsUsingBlock:^(PHAsset *a, NSUInteger idx, BOOL *stop) {
            PHAssetChangeRequest *cr = [PHAssetChangeRequest changeRequestForAsset:a];
            cr.location = newLoc;
        }];
    } error:&err];
    if (!ok) {
        printJSON(@{@"ok": @NO, @"error": err ? err.localizedDescription : @"Ort konnte nicht geändert werden"});
        return 1;
    }
    printJSON(@{@"ok": @YES, @"updated": @(assets.count), @"cleared": @(clearLoc)});
    return 0;
}

static uint64_t computeDHashFromCGImage(CGImageRef cgImg) {
    const size_t w = 9, h = 8;
    uint8_t pixels[9 * 8];
    memset(pixels, 0, sizeof(pixels));
    CGColorSpaceRef cs = CGColorSpaceCreateDeviceGray();
    CGContextRef ctx = CGBitmapContextCreate(pixels, w, h, 8, w, cs, (CGBitmapInfo)kCGImageAlphaNone);
    CGColorSpaceRelease(cs);
    if (!ctx) return 0;
    CGContextSetInterpolationQuality(ctx, kCGInterpolationLow);
    CGContextDrawImage(ctx, CGRectMake(0, 0, w, h), cgImg);
    CGContextRelease(ctx);

    uint64_t hash = 0;
    int bit = 0;
    for (size_t y = 0; y < h; y++) {
        for (size_t x = 0; x < w - 1; x++) {
            if (pixels[y * w + x] > pixels[y * w + x + 1]) {
                hash |= (1ULL << bit);
            }
            bit++;
        }
    }
    return hash;
}

static int cmdHashes(NSString *outPath) {
    PHAuthorizationStatus st = ensureAuthorized(YES);
    if (st != PHAuthorizationStatusAuthorized && st != PHAuthorizationStatusLimited) {
        printJSON(@{@"ok": @NO, @"error": @"Keine Berechtigung für Fotos"});
        return 1;
    }
    NSDictionary *req = readStdinJSON();
    NSArray *ids = req[@"ids"];
    if (![ids isKindOfClass:[NSArray class]] || ids.count == 0) {
        printJSON(@{@"event": @"done", @"ok": @YES, @"hashes": @{}});
        return 0;
    }

    PHFetchResult<PHAsset *> *fetched = [PHAsset fetchAssetsWithLocalIdentifiers:ids options:nil];
    PHImageRequestOptions *fastOpts = [[PHImageRequestOptions alloc] init];
    fastOpts.synchronous = YES;
    fastOpts.networkAccessAllowed = NO;
    fastOpts.deliveryMode = PHImageRequestOptionsDeliveryModeFastFormat;
    fastOpts.resizeMode = PHImageRequestOptionsResizeModeFast;

    PHImageRequestOptions *netOpts = [[PHImageRequestOptions alloc] init];
    netOpts.synchronous = YES;
    netOpts.networkAccessAllowed = YES;
    netOpts.deliveryMode = PHImageRequestOptionsDeliveryModeFastFormat;
    netOpts.resizeMode = PHImageRequestOptionsResizeModeFast;

    CGSize thumbSize = CGSizeMake(64, 64);
    NSMutableDictionary<NSString *, NSString *> *hashes = [NSMutableDictionary dictionaryWithCapacity:fetched.count];
    NSUInteger total = fetched.count;

    [fetched enumerateObjectsUsingBlock:^(PHAsset *asset, NSUInteger idx, BOOL *stop) {
        @autoreleasepool {
            if (asset.mediaType != PHAssetMediaTypeImage) return;
            __block uint64_t hVal = 0;
            __block BOOL gotImg = NO;

            void (^handleImg)(NSImage * _Nullable, NSDictionary * _Nullable) = ^(NSImage * _Nullable image, NSDictionary * _Nullable info) {
                if (!image) return;
                CGImageRef cgImg = [image CGImageForProposedRect:NULL context:nil hints:nil];
                if (!cgImg) return;
                hVal = computeDHashFromCGImage(cgImg);
                gotImg = YES;
            };

            [[PHImageManager defaultManager] requestImageForAsset:asset
                                                       targetSize:thumbSize
                                                      contentMode:PHImageContentModeAspectFill
                                                          options:fastOpts
                                                    resultHandler:handleImg];
            if (!gotImg) {
                [[PHImageManager defaultManager] requestImageForAsset:asset
                                                           targetSize:thumbSize
                                                          contentMode:PHImageContentModeAspectFill
                                                              options:netOpts
                                                        resultHandler:handleImg];
            }
            if (gotImg) {
                hashes[asset.localIdentifier] = [NSString stringWithFormat:@"%016llx", hVal];
            }
            if (((idx + 1) % 80 == 0) || (idx + 1 == total)) {
                printJSON(@{@"event": @"progress", @"done": @(idx + 1), @"total": @(total)});
            }
        }
    }];

    if (outPath.length > 0) {
        NSError *err = nil;
        NSData *data = [NSJSONSerialization dataWithJSONObject:hashes options:0 error:&err];
        if (!data || ![data writeToFile:outPath options:NSDataWritingAtomic error:&err]) {
            printJSON(@{@"event": @"done", @"ok": @NO, @"error": err ? err.localizedDescription : @"Konnte Hashes nicht schreiben"});
            return 1;
        }
        printJSON(@{@"event": @"done", @"ok": @YES, @"count": @(hashes.count), @"out": outPath});
    } else {
        printJSON(@{@"event": @"done", @"ok": @YES, @"count": @(hashes.count), @"hashes": hashes});
    }
    return 0;
}

static void applyAssetDates(NSString *path, PHAsset *asset) {
    if (!asset.creationDate) return;
    [[NSFileManager defaultManager] setAttributes:@{
        NSFileCreationDate: asset.creationDate,
        NSFileModificationDate: asset.creationDate
    } ofItemAtPath:path error:nil];
}

static BOOL exportAssetAsJPEG(PHAsset *asset, NSString *targetPath, NSError **outError) {
    PHImageRequestOptions *opts = [[PHImageRequestOptions alloc] init];
    opts.synchronous = YES;
    opts.networkAccessAllowed = YES;
    opts.version = PHImageRequestOptionsVersionCurrent;
    opts.deliveryMode = PHImageRequestOptionsDeliveryModeHighQualityFormat;

    __block BOOL success = NO;
    __block NSError *localErr = nil;

    [[PHImageManager defaultManager] requestImageDataAndOrientationForAsset:asset
                                                                    options:opts
                                                              resultHandler:^(NSData * _Nullable imageData, NSString * _Nullable dataUTI, CGImagePropertyOrientation orientation, NSDictionary * _Nullable info) {
        if (!imageData) {
            localErr = info[PHImageErrorKey];
            return;
        }
        CGImageSourceRef src = CGImageSourceCreateWithData((__bridge CFDataRef)imageData, NULL);
        if (!src) return;
        NSDictionary *props = (__bridge_transfer NSDictionary *)CGImageSourceCopyPropertiesAtIndex(src, 0, NULL);
        NSMutableDictionary *destProps = props ? [props mutableCopy] : [NSMutableDictionary dictionary];
        destProps[(__bridge NSString *)kCGImageDestinationLossyCompressionQuality] = @(0.92);

        NSURL *destURL = [NSURL fileURLWithPath:targetPath];
        CGImageDestinationRef dest = CGImageDestinationCreateWithURL((__bridge CFURLRef)destURL,
                                                                     (__bridge CFStringRef)UTTypeJPEG.identifier,
                                                                     1, NULL);
        if (dest) {
            CGImageDestinationAddImageFromSource(dest, src, 0, (__bridge CFDictionaryRef)destProps);
            success = CGImageDestinationFinalize(dest);
            CFRelease(dest);
        }
        CFRelease(src);
    }];

    if (!success && outError) {
        *outError = localErr ?: [NSError errorWithDomain:@"fotos_helfer" code:1 userInfo:@{NSLocalizedDescriptionKey: @"JPEG-Export fehlgeschlagen"}];
    }
    if (success) {
        applyAssetDates(targetPath, asset);
    }
    return success;
}

static BOOL exportAssetOriginal(PHAsset *asset, NSString *targetPath, NSError **outError) {
    NSArray<PHAssetResource *> *resources = [PHAssetResource assetResourcesForAsset:asset];
    PHAssetResource *chosen = nil;
    // Bevorzuge FullSize / Photo / Video
    for (PHAssetResource *r in resources) {
        if (asset.mediaType == PHAssetMediaTypeVideo) {
            if (r.type == PHAssetResourceTypeFullSizeVideo) { chosen = r; break; }
            if (r.type == PHAssetResourceTypeVideo && !chosen) chosen = r;
        } else {
            if (r.type == PHAssetResourceTypeFullSizePhoto) { chosen = r; break; }
            if (r.type == PHAssetResourceTypePhoto && !chosen) chosen = r;
        }
    }
    if (!chosen) chosen = resources.firstObject;
    if (!chosen) {
        if (outError) *outError = [NSError errorWithDomain:@"fotos_helfer" code:2 userInfo:@{NSLocalizedDescriptionKey: @"Keine Mediendatei gefunden"}];
        return NO;
    }

    PHAssetResourceRequestOptions *opts = [[PHAssetResourceRequestOptions alloc] init];
    opts.networkAccessAllowed = YES;

    NSURL *destURL = [NSURL fileURLWithPath:targetPath];
    dispatch_semaphore_t sem = dispatch_semaphore_create(0);
    __block NSError *writeErr = nil;

    [[PHAssetResourceManager defaultManager] writeDataForAssetResource:chosen
                                                                toFile:destURL
                                                               options:opts
                                                     completionHandler:^(NSError * _Nullable error) {
        writeErr = error;
        dispatch_semaphore_signal(sem);
    }];
    dispatch_semaphore_wait(sem, DISPATCH_TIME_FOREVER);

    if (writeErr) {
        if (outError) *outError = writeErr;
        return NO;
    }
    applyAssetDates(targetPath, asset);
    return YES;
}

static int cmdExport(void) {
    PHAuthorizationStatus st = ensureAuthorized(YES);
    if (st != PHAuthorizationStatusAuthorized && st != PHAuthorizationStatusLimited) {
        printJSON(@{@"ok": @NO, @"error": @"Keine Berechtigung für Fotos"});
        return 1;
    }
    NSDictionary *req = readStdinJSON();
    NSArray *items = req[@"items"];
    NSString *fmt = [req[@"format"] isKindOfClass:[NSString class]] ? req[@"format"] : @"original";
    BOOL skipExisting = (req[@"skip_existing"] == nil) ? YES : [req[@"skip_existing"] boolValue];

    if (![items isKindOfClass:[NSArray class]] || items.count == 0) {
        printJSON(@{@"ok": @NO, @"error": @"Keine Export-Einträge"});
        return 1;
    }

    NSMutableArray *allIds = [NSMutableArray arrayWithCapacity:items.count];
    for (NSDictionary *it in items) {
        if ([it[@"id"] isKindOfClass:[NSString class]]) [allIds addObject:it[@"id"]];
    }
    PHFetchResult<PHAsset *> *fetched = [PHAsset fetchAssetsWithLocalIdentifiers:allIds options:nil];
    NSMutableDictionary<NSString *, PHAsset *> *byId = [NSMutableDictionary dictionaryWithCapacity:fetched.count];
    [fetched enumerateObjectsUsingBlock:^(PHAsset *a, NSUInteger idx, BOOL *stop) {
        byId[a.localIdentifier] = a;
    }];

    NSFileManager *fm = [NSFileManager defaultManager];
    NSUInteger total = items.count;
    NSUInteger exported = 0, skipped = 0, failed = 0;

    for (NSUInteger i = 0; i < total; i++) {
        @autoreleasepool {
            NSDictionary *it = items[i];
            NSString *aid = it[@"id"] ?: @"";
            NSString *target = it[@"target"] ?: @"";
            PHAsset *asset = byId[aid];

            if (!asset || target.length == 0) {
                failed++;
                printJSON(@{@"event": @"progress", @"done": @(i+1), @"total": @(total), @"id": aid, @"status": @"error", @"error": @"Foto nicht gefunden"});
                continue;
            }

            NSString *dir = [target stringByDeletingLastPathComponent];
            [fm createDirectoryAtPath:dir withIntermediateDirectories:YES attributes:nil error:nil];

            if (skipExisting && [fm fileExistsAtPath:target]) {
                skipped++;
                printJSON(@{@"event": @"progress", @"done": @(i+1), @"total": @(total), @"id": aid, @"status": @"skipped", @"target": target});
                continue;
            }

            // Falls Datei existiert und skipExisting=NO, alte entfernen damit writeDataForAssetResource nicht scheitert
            if ([fm fileExistsAtPath:target]) {
                [fm removeItemAtPath:target error:nil];
            }

            NSError *err = nil;
            BOOL ok = NO;
            if ([fmt isEqualToString:@"jpeg"] && asset.mediaType == PHAssetMediaTypeImage) {
                ok = exportAssetAsJPEG(asset, target, &err);
            } else {
                ok = exportAssetOriginal(asset, target, &err);
            }

            if (ok) {
                exported++;
                printJSON(@{@"event": @"progress", @"done": @(i+1), @"total": @(total), @"id": aid, @"status": @"ok", @"target": target});
            } else {
                failed++;
                printJSON(@{@"event": @"progress", @"done": @(i+1), @"total": @(total), @"id": aid, @"status": @"error", @"error": err ? err.localizedDescription : @"Export fehlgeschlagen"});
            }
        }
    }

    printJSON(@{
        @"event": @"done",
        @"ok": @YES,
        @"exported": @(exported),
        @"skipped": @(skipped),
        @"failed": @(failed),
        @"total": @(total)
    });
    return 0;
}

int main(int argc, const char * argv[]) {
    @autoreleasepool {
        if (argc < 2) {
            printJSON(@{@"ok": @NO, @"error": @"Befehl fehlt (status|request|scan|thumb|geocode|revgeocode|delete|album_add|favorite|export)"});
            return 1;
        }
        NSString *cmd = [NSString stringWithUTF8String:argv[1]];

        if ([cmd isEqualToString:@"status"]) {
            return cmdStatus(NO);
        } else if ([cmd isEqualToString:@"request"]) {
            return cmdStatus(YES);
        } else if ([cmd isEqualToString:@"scan"]) {
            NSString *outPath = @"";
            if (argc >= 4 && strcmp(argv[2], "--out") == 0) {
                outPath = [NSString stringWithUTF8String:argv[3]];
            }
            return cmdScan(outPath);
        } else if ([cmd isEqualToString:@"thumb"]) {
            if (argc < 4) {
                printJSON(@{@"ok": @NO, @"error": @"thumb <id> <out_jpg> [max_px]"});
                return 1;
            }
            NSString *aid = [NSString stringWithUTF8String:argv[2]];
            NSString *out = [NSString stringWithUTF8String:argv[3]];
            int maxPx = (argc >= 5) ? atoi(argv[4]) : 360;
            if (maxPx < 64) maxPx = 360;
            return cmdThumb(aid, out, maxPx);
        } else if ([cmd isEqualToString:@"geocode"]) {
            if (argc < 3) {
                printJSON(@{@"ok": @NO, @"error": @"geocode <ort>"});
                return 1;
            }
            return cmdGeocode([NSString stringWithUTF8String:argv[2]]);
        } else if ([cmd isEqualToString:@"revgeocode"]) {
            if (argc < 4) {
                printJSON(@{@"ok": @NO, @"error": @"revgeocode <lat> <lon>"});
                return 1;
            }
            return cmdRevGeocode(atof(argv[2]), atof(argv[3]));
        } else if ([cmd isEqualToString:@"delete"]) {
            return cmdDelete();
        } else if ([cmd isEqualToString:@"album_add"]) {
            return cmdAlbumAdd();
        } else if ([cmd isEqualToString:@"favorite"]) {
            return cmdFavorite();
        } else if ([cmd isEqualToString:@"set_location"]) {
            return cmdSetLocation();
        } else if ([cmd isEqualToString:@"hashes"]) {
            NSString *outPath = @"";
            if (argc >= 4 && strcmp(argv[2], "--out") == 0) {
                outPath = [NSString stringWithUTF8String:argv[3]];
            }
            return cmdHashes(outPath);
        } else if ([cmd isEqualToString:@"export"]) {
            return cmdExport();
        }

        printJSON(@{@"ok": @NO, @"error": [NSString stringWithFormat:@"Unbekannter Befehl: %@", cmd]});
        return 1;
    }
}
