/**
 * IndexedDB Database Setup
 * 
 * Client-side database for offline support and caching.
 */

import Dexie, { type Table } from "dexie";

// ==================== Database Interfaces ====================

export interface CachedUser {
  id: number;
  email: string;
  username: string;
  full_name?: string;
  avatar_url?: string;
  created_at: string;
  cached_at: string;
}

export interface OfflineAction {
  id?: number;
  type: string;
  endpoint: string;
  method: string;
  data: any;
  timestamp: string;
  synced: boolean;
}

// ==================== Database Class ====================

class AppDatabase extends Dexie {
  users!: Table<CachedUser, number>;
  offlineActions!: Table<OfflineAction, number>;

  constructor() {
    super("aiAgentDB");

    this.version(1).stores({
      users: "id, email, username, cached_at",
      offlineActions: "++id, type, timestamp, synced",
    });
  }
}

// ==================== Database Instance ====================

export const db = new AppDatabase();

// ==================== Exports ====================

export default db;
