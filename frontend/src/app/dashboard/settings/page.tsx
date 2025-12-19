'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { User, Mail, Shield, Bell, Moon, Settings as SettingsIcon } from 'lucide-react';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

interface UserProfile {
  id: number;
  username: string;
  created_at: string;
}

export default function SettingsPage() {
  const router = useRouter();
  const [profile, setProfile] = useState<UserProfile | null>(null);

  useEffect(() => {
    const fetchProfile = async () => {
      const token = localStorage.getItem('token');
      if (!token) return;

      try {
        const response = await fetch(`${API_URL}/auth/me`, {
          headers: { 'Authorization': `Bearer ${token}` }
        });
        if (response.ok) {
          const data = await response.json();
          setProfile(data);
        }
      } catch (err) {
        console.error(err);
      }
    };
    fetchProfile();
  }, []);

  return (
    <>
      <header className="mb-8">
        <h1 className="text-2xl font-bold text-slate-900">Account Settings</h1>
        <p className="text-slate-500">Manage your profile and application preferences.</p>
      </header>

      <div className="space-y-6 max-w-2xl">
        
        {/* Profile Card */}
        <div className="card-saas overflow-hidden">
          <div className="p-6 border-b border-slate-100">
            <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
              <User size={20} className="text-primary-600" />
              Profile Information
            </h2>
          </div>
          <div className="p-6 space-y-4">
            <div className="grid grid-cols-2 gap-4">
               <div>
                 <label className="label-saas">Username</label>
                 <div className="text-slate-900 font-medium">{profile?.username || 'Loading...'}</div>
               </div>
               <div>
                 <label className="label-saas">User ID</label>
                 <div className="text-slate-900 font-medium">#{profile?.id || '...'}</div>
               </div>
            </div>
            <div>
                 <label className="label-saas">Member Since</label>
                 <div className="text-slate-500">
                    {profile ? new Date(profile.created_at).toLocaleDateString() : '...'}
                 </div>
            </div>
          </div>
        </div>

        {/* Preferences */}
        <div className="card-saas overflow-hidden">
          <div className="p-6 border-b border-slate-100">
            <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
              <SettingsIcon className="text-primary-600" size={20} />
              Preferences
            </h2>
          </div>
          <div className="divide-y divide-slate-100">
            <div className="p-4 flex items-center justify-between hover:bg-slate-50 transition-colors cursor-pointer">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-slate-100 rounded-lg text-slate-600">
                  <Moon size={18} />
                </div>
                <div>
                  <div className="font-medium text-slate-900">Dark Mode</div>
                  <div className="text-xs text-slate-500">Switch between light and dark themes</div>
                </div>
              </div>
              <div className="h-6 w-11 bg-slate-200 rounded-full relative">
                 <div className="h-4 w-4 bg-white rounded-full absolute top-1 left-1 shadow-sm"></div>
              </div>
            </div>

            <div className="p-4 flex items-center justify-between hover:bg-slate-50 transition-colors cursor-pointer">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-slate-100 rounded-lg text-slate-600">
                  <Bell size={18} />
                </div>
                <div>
                  <div className="font-medium text-slate-900">Email Notifications</div>
                  <div className="text-xs text-slate-500">Receive weekly summary reports</div>
                </div>
              </div>
              <div className="h-6 w-11 bg-primary-600 rounded-full relative">
                 <div className="h-4 w-4 bg-white rounded-full absolute top-1 right-1 shadow-sm"></div>
              </div>
            </div>
          </div>
        </div>

        {/* Danger Zone */}
        <div className="card-saas border-red-200">
           <div className="p-6">
              <h3 className="text-lg font-bold text-red-700 mb-2">Danger Zone</h3>
              <p className="text-sm text-red-600 mb-4">Deleting your account will remove all prediction history permanently.</p>
              <button className="px-4 py-2 bg-white border border-red-200 text-red-600 rounded-lg text-sm font-medium hover:bg-red-50 transition-colors">
                Delete Account
              </button>
           </div>
        </div>

      </div>
    </>
  );
}
