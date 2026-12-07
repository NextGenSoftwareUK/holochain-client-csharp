using System.Collections.Concurrent;

namespace NextGenSoftware.Holochain.HoloNET.Client
{
    /// <summary>
    /// What HoloNET knows about the requests in progress, by request id. Requests are sent from any number of threads while replies
    /// arrive on another, and a plain Dictionary loses or mixes up entries when that happens (a reply is then taken for another
    /// request's, or its caller waits for ever).
    /// </summary>
    public class ConcurrentLookup<T> : ConcurrentDictionary<string, T>
    {
        /// <summary>Remove an entry; false if it wasn't there.</summary>
        public bool Remove(string key) => TryRemove(key, out _);
    }
}
