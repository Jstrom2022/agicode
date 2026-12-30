/* eslint-disable @typescript-eslint/require-await */
import { CapacitorException, WebPlugin } from '@capacitor/core';
import { KeychainAccess, StorageError, StorageErrorType, } from './definitions.js';
function isStorageErrorType(value) {
    return Object.values(StorageErrorType).includes(value);
}
// oxlint-disable eslint/class-methods-use-this -- Protected methods don't use `this` but need to be overridden
export class SecureStorageBase extends WebPlugin {
    constructor() {
        super(...arguments);
        this.prefix = 'capacitor-storage_';
        this.sync = false;
        this.access = KeychainAccess.whenUnlocked;
    }
    static missingKey() {
        throw new StorageError('No key provided', StorageErrorType.missingKey);
    }
    async setSynchronize(sync) {
        this.sync = sync;
    }
    async getSynchronize() {
        return this.sync;
    }
    async setDefaultKeychainAccess(access) {
        this.access = access;
    }
    async tryOperation(operation) {
        try {
            return await operation();
        }
        catch (error) {
            if (error instanceof CapacitorException) {
                // A native call rejects with the code its plugin passed, which
                // CapacitorException types as one of Capacitor's own codes.
                const code = error.code;
                if (isStorageErrorType(code)) {
                    throw new StorageError(error.message, code);
                }
            }
            throw error;
        }
    }
    async get(key, convertDate = true, sync) {
        if (key) {
            const { data } = await this.tryOperation(async () => this.internalGetItem({
                prefixedKey: this.prefixedKey(key),
                sync: sync !== null && sync !== void 0 ? sync : this.sync,
            }));
            if (data === null) {
                return null;
            }
            if (convertDate) {
                const date = parseISODate(data);
                if (date) {
                    return date;
                }
            }
            try {
                // eslint-disable-next-line @typescript-eslint/no-unsafe-type-assertion
                return JSON.parse(data);
            }
            catch (_a) {
                throw new StorageError('Invalid data', StorageErrorType.invalidData);
            }
        }
        return SecureStorageBase.missingKey();
    }
    async getItem(key) {
        if (key) {
            const { data } = await this.tryOperation(async () => this.internalGetItem({
                prefixedKey: this.prefixedKey(key),
                sync: this.sync,
            }));
            return data;
        }
        return null;
    }
    async set(key, data, convertDate = true, sync, access) {
        if (key) {
            let convertedData = data;
            if (convertDate && data instanceof Date) {
                convertedData = data.toISOString();
            }
            return this.tryOperation(async () => this.internalSetItem({
                prefixedKey: this.prefixedKey(key),
                data: JSON.stringify(convertedData),
                sync: sync !== null && sync !== void 0 ? sync : this.sync,
                access: access !== null && access !== void 0 ? access : this.access,
            }));
        }
        return SecureStorageBase.missingKey();
    }
    async setItem(key, value) {
        if (key) {
            return this.tryOperation(async () => this.internalSetItem({
                prefixedKey: this.prefixedKey(key),
                data: value,
                sync: this.sync,
                access: this.access,
            }));
        }
        return SecureStorageBase.missingKey();
    }
    async remove(key, sync) {
        if (key) {
            const { success } = await this.tryOperation(async () => this.internalRemoveItem({
                prefixedKey: this.prefixedKey(key),
                sync: sync !== null && sync !== void 0 ? sync : this.sync,
            }));
            return success;
        }
        return SecureStorageBase.missingKey();
    }
    async removeItem(key) {
        if (key) {
            await this.tryOperation(async () => this.internalRemoveItem({
                prefixedKey: this.prefixedKey(key),
                sync: this.sync,
            }));
            return;
        }
        SecureStorageBase.missingKey();
    }
    async clear(sync) {
        await this.tryOperation(async () => this.internalClearItemsWithPrefix({
            prefix: this.prefix,
            sync: sync !== null && sync !== void 0 ? sync : this.sync,
        }));
    }
    async keys(sync) {
        const { keys } = await this.tryOperation(async () => this.internalGetPrefixedKeys({
            prefix: this.prefix,
            sync: sync !== null && sync !== void 0 ? sync : this.sync,
        }));
        const prefixLength = this.prefix.length;
        return keys.map((key) => key.slice(prefixLength));
    }
    async getKeyPrefix() {
        return this.prefix;
    }
    async setKeyPrefix(prefix) {
        if (prefix.trim().length === 0) {
            throw new StorageError('Blank prefix provided', StorageErrorType.missingPrefix);
        }
        this.prefix = prefix;
    }
    prefixedKey(key) {
        return this.prefix + key;
    }
}
// RegExp to match an ISO 8601 date string in the form YYYY-MM-DDTHH:mm:ss.sssZ
const isoDateRE = /^"(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})\.(\d{3})Z"$/u;
function parseISODate(isoDate) {
    const match = isoDateRE.exec(isoDate);
    if (match) {
        const year = Number(match[1]);
        const month = Number(match[2]) - 1; // month is zero-based
        const day = Number(match[3]);
        const hour = Number(match[4]);
        const minute = Number(match[5]);
        const second = Number(match[6]);
        const millis = Number(match[7]);
        const epochTime = Date.UTC(year, month, day, hour, minute, second, millis);
        return new Date(epochTime);
    }
    return null;
}
/* eslint-enable @typescript-eslint/require-await */
